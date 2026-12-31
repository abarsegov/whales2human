$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s120-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1560,1160)
$g=[System.Drawing.Graphics]::FromImage($bmp)
$g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$g.SmoothingMode=[Drawing.Drawing2D.SmoothingMode]::AntiAlias
function New-PlotBrush([string]$color){return [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($color))}
$ink=New-PlotBrush '#152E46'
$grey=New-PlotBrush '#4D6576'
$low=New-PlotBrush '#006F79'
$high=New-PlotBrush '#C74419'
$faint=New-PlotBrush '#EFF4F7'
$grid=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#D7E0E7'),1)
$base=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#BACDD7'),1)
$fonts=@{}
function Write-PlotText([string]$label, [int]$x, [int]$y,[int]$size,$brush,[int]$bold=0){
    $key="$size-$bold"
    if(-not $fonts.ContainsKey($key)){ $fonts[$key]=[Drawing.Font]::new('Segoe UI',$size,[Drawing.FontStyle]$bold,[Drawing.GraphicsUnit]::Pixel) }
    $g.DrawString($label,$fonts[$key],$brush,[float]$x,[float]$y)
}
$blue=New-PlotBrush '#DDECF2'
$green=New-PlotBrush '#D7F0EC'
$orange=New-PlotBrush '#FBE7DE'
$soft=New-PlotBrush '#EFE9F7'
$strong=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#30536A'),3)
$weak=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#93A6B4'),2)
$weak.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash

function Write-Cell([string]$label,[int]$x,[int]$y,[int]$size,$brush,[int]$bold=0){
    $key="$size-$bold"
    if(-not $fonts.ContainsKey($key)){ $fonts[$key]=[Drawing.Font]::new('Segoe UI',$size,[Drawing.FontStyle]$bold,[Drawing.GraphicsUnit]::Pixel) }
    $w=$g.MeasureString($label,$fonts[$key]).Width
    Write-PlotText $label ($x-[int]($w/2)) $y $size $brush $bold
}


$slate=New-PlotBrush '#42627B'
$purple=New-PlotBrush '#775292'
$goal=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#B33E1E'),3)
$goal.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash
$halo=[Drawing.Pen]::new([Drawing.Color]::White,2)
function Format-Rate([double]$number){
    return ($number*100).ToString('0.0',$ru)+'%'
}
try{
    $g.Clear([Drawing.Color]::White)
    $v=Get-DataTable 'power'
    $old=Get-DataTable 'pilot'
    Write-PlotText 'ПЕЛЕНГ    /    S120       •       СИНТЕТИЧЕСКИЕ ДАННЫЕ' 61 33 22 $low 1
    Write-PlotText 'Сила различий помогает распознать переключение' 58 80 46 $ink 1
    Write-PlotText 'В каждой из 1 024 симуляций сравнивались 48 пар рядов с одинаковыми модулями задержек.' 62 150 25 $grey
    Write-PlotText 'Доля экспериментов, в которых тест отличил переключение от плавного процесса' 60 222 29 $ink 1
    $labels=@('Все 48 пар','Без ничьих','С учётом силы различий')
    $methods=@('W','F','Q')
    for($j=0;$j -lt 2;$j++){
        $axis=@('E','A')[$j]
        $head=@('Точная шкала','Неизвестны ноль и масштаб')[$j]
        $x=485+516*$j
        Write-PlotText $head $x 292 25 $ink 1
        for($i=0;$i -lt 3;$i++){
            $y=360+83*$i
            if($j -eq 0){Write-PlotText $labels[$i] 60 ($y+1) 25 $ink 1}
            $item=$v|Where-Object {$_.axis -eq $axis -and $_.method -eq $methods[$i] -and $_.pair -eq 'GS'}
            $color=if($i -eq 2){$low}else{$slate}
            $value=(Format-Rate $item.rate)+'    ('+(Format-Rate $item.low)+' – '+(Format-Rate $item.high)+')'
            Write-PlotText $value $x ($y-11) 23 $color 1
            $g.FillRectangle($faint,$x,($y+25),440,19)
            $g.FillRectangle($color,$x,($y+25),[float](440*[double]$item.rate),19)
            $g.DrawLine($goal,($x+352),($y+19),($x+352),($y+50))
        }
    }
    Write-PlotText 'В скобках даны одновременные 99%-е интервалы. Пунктир отмечает целевую мощность 80%.' 61 596 22 $grey
    $g.DrawLine($base,62,661,1498,661)
    Write-PlotText 'Архив WhAM проверен отдельно. Здесь модули задержек различались.' 60 691 30 $ink 1
    Write-PlotText 'Сумма весов по 48 парам при сравнении с плавным процессом. Вклад одной пары ограничен 16 баллами.' 61 748 24 $grey
    $arms=@('H','U','Y','M')
    $names=@('Проекция WhAM','Акустика, 4 полосы','Истинная задержка','Модуль задержки')
    $ref=($old|Where-Object {$_.pair -eq 'GS' -and $_.arm -in $arms})
    $mx=($ref|ForEach-Object {[math]::Max([int]$_.qplus,[int]$_.qminus)}|Measure-Object -Maximum).Maximum
    $scale=325/[math]::Max(1,$mx)
    Write-PlotText 'В пользу плавного процесса' 529 812 21 $slate 1
    Write-PlotText 'В пользу переключения' 1030 812 21 $low 1
    $center=974
    $g.DrawLine($strong,$center,851,$center,1061)
    for($i=0;$i -lt 4;$i++){
        $y=863+53*$i
        $row=$ref|Where-Object {$_.arm -eq $arms[$i]}
        Write-PlotText $names[$i] 61 ($y-6) 24 $ink 1
        $l=[int]($scale*[int]$row.qminus)
        $r=[int]($scale*[int]$row.qplus)
        $g.FillRectangle($slate,($center-2-$l),$y,$l,22)
        $g.FillRectangle($low,($center+2),$y,$r,22)
        Write-Cell $row.qminus ($center-39-$l) ($y-6) 22 $slate 1
        Write-Cell $row.qplus ($center+39+$r) ($y-6) 22 $low 1
    }
    Write-PlotText 'Ни один из методов в архиве не прошёл порог сравнения с плавным процессом.' 61 1092 22 $grey
    $bmp.Save((Join-Path $PSScriptRoot 's120-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
