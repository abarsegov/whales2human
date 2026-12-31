$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s119-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1540,1200)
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
try{
    $g.Clear([Drawing.Color]::White)
    $forecast=Get-DataTable 'power'
    $table=Get-DataTable 'pilot'
    Write-PlotText 'ПЕЛЕНГ   /   S119      •      СИНТЕТИЧЕСКИЕ ДАННЫЕ' 59 33 22 $low 1
    Write-PlotText 'Можно ли отличить переключение от плавного процесса?' 56 76 44 $ink 1
    Write-PlotText 'В каждой паре модули задержек совпадают у всех 30 событий. Различается только последовательность знаков.' 60 143 24 $grey
    Write-PlotText 'Как часто тест обнаружит разницу на идеальных измерениях' 58 211 32 $ink 1
    Write-PlotText 'Мощность теста для 48 и 192 пар. В скобках указаны одновременные 99%-е границы симуляции.' 60 260 24 $grey
    $labels=@('Известна точная шкала','Неизвестны ноль и масштаб','Корреляция соседних рангов')
    $methods=@('E','A','L')
    for($j=0;$j -lt 2;$j++){
        $n=@(48,192)[$j]
        $x=531+473*$j
        Write-PlotText ("$n пар") $x 322 26 $ink 1
        Write-PlotText 'цель 80%' ($x+305) 326 20 $high
        for($i=0;$i -lt 3;$i++){
            $y=388+82*$i
            if($j -eq 0){Write-PlotText $labels[$i] 60 ($y+1) 25 $ink 1}
            $v=$forecast|Where-Object {$_.pair -eq 'GS' -and $_.method -eq $methods[$i] -and $_.n -eq $n}
            $color=if($i -eq 1){$low}else{$slate}
            $s=([double]$v.power*100).ToString('0.0',$ru)+'%   ('+([double]$v.low*100).ToString('0.0',$ru)+'–'+([double]$v.high*100).ToString('0.0',$ru)+'%)'
            Write-PlotText $s $x ($y-14) 23 $color 1
            $g.FillRectangle($faint,$x,($y+23),400,17)
            $g.FillRectangle($color,$x,($y+23),[float](400*[double]$v.power),17)
            $g.DrawLine($goal,$x+320,$y+17,$x+320,$y+46)
        }
    }
    $g.DrawLine($base,61,637,1478,637)
    Write-PlotText 'Отдельная проверка на прежних записях WhAM' 58 669 34 $ink 1
    Write-PlotText 'Здесь модули задержек не совпадали. Для успеха нужны 32 из 48 пар с верным ответом в обеих нарезках.' 60 727 24 $grey
    $labels=@('Проекция WhAM','Акустика, 4 полосы','Точная задержка','Только модуль задержки')
    $arms=@('H','U','Y','M')
    for($j=0;$j -lt 2;$j++){
        $x=518+$j*479
        $tag=@('GS','GI')[$j]
        $title=@('Сравнение с плавным процессом','С независимыми задержками')[$j]
        Write-PlotText $title $x 790 23 $ink 1
        for($i=0;$i -lt 4;$i++){
            $y=848+$i*47
            $v=$table|Where-Object {$_.arm -eq $arms[$i] -and $_.pair -eq $tag}
            if($j -eq 0){Write-PlotText $labels[$i] 60 ($y-7) 23 $ink 1}
            $color=if($i -eq 0){$low}elseif($i -eq 3){$high}else{$slate}
            $g.FillRectangle($faint,$x,$y,336,19)
            $g.FillRectangle($color,$x,$y,(7*[int]$v.wins),19)
            $g.DrawLine($strong,($x+224),($y-4),($x+224),($y+23))
            Write-PlotText $v.wins ($x+354) ($y-7) 24 $color 1
        }
    }
    $g.FillRectangle($orange,61,1058,1413,108)
    Write-PlotText 'Дискретность не подтверждена. В архиве прошёл даже тест по модулю без знака.' 78 1071 27 $ink 1
    Write-PlotText 'При уточнении расчёта изменились два решения контрольной проекции. Допускалось одно.' 79 1118 23 $ink
    $bmp.Save((Join-Path $PSScriptRoot 's119-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
