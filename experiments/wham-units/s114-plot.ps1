$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s114-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1550,1250)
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
$curve=[Drawing.Pen]::new($low,5)
$level=[Drawing.Pen]::new($high,5)
function Get-Rate($x){return ([double]$x*100).ToString('0.0',$ru)+'%'}
try{
    $g.Clear([Drawing.Color]::White)
    $data=Get-DataTable 'summary'
    $real=Get-DataTable 'observed'
    Write-PlotText 'ПЕЛЕНГ     /     S114     /     СИНТЕТИЧЕСКАЯ ПРОВЕРКА' 57 25 19 $slate 1
    Write-PlotText 'Плавная зависимость может выглядеть как три уровня' 55 69 45 $ink 1
    Write-PlotText 'При разном вкладе шума эти два механизма дают одинаковое распределение пар наблюдений.' 57 139 26 $grey
    Write-PlotText 'Отклик до добавления шума' 65 207 25 $ink 1
    foreach($i in -1,0,1){
        $cy=385-$i*90
        $g.DrawLine($grid,117,$cy,735,$cy)
        Write-Cell "$i" 88 ($cy-14) 20 $grey
    }
    for($i=0;$i -le 3;$i++){
        $cx=117+$i*206
        $g.DrawLine($grid,$cx,246,$cx,526)
        Write-Cell (@('0','1/3','2/3','1')[$i]) $cx 533 19 $grey
    }
    Write-Cell 'Непрерывная входная величина' 426 565 21 $slate
    # Draw the inverse CDF parametrically. Integrate its density at midpoints.
    $sum=0.
    $pts=[System.Collections.Generic.List[Drawing.PointF]]::new()
    for($j=-2400;$j -lt 2400;$j++){
        $t=($j+.5)/1000
        foreach($m in -1,0,1){
            $sum+=[math]::Exp(-.5*[math]::Pow(($t-$m)/.144,2))/(3000*.144*[math]::Sqrt(2*[math]::PI))
        }
        $s=($j+1)/1000
        if([math]::Abs($s) -le 1.55){
            $pts.Add([Drawing.PointF]::new([single](117+618*$sum),[single](385-90*$s)))
        }
    }
    if([math]::Abs(1-$sum) -gt 1e-8){throw 'Integration'}
    $g.DrawLines($curve,$pts.ToArray())
    for($i=0;$i -lt 3;$i++){
        $y=475-90*$i
        $x=117+206*$i
        $g.DrawLine($level,$x,$y,($x+206),$y)
    }
    $g.DrawLine($level,812,273,871,273)
    Write-PlotText 'Три заданных уровня' 893 251 28 $high 1
    Write-PlotText 'Каждое событие получает один из трёх баллов.' 810 307 23 $grey
    Write-PlotText 'К нему добавляется случайный разброс.' 810 342 23 $grey
    $g.DrawLine($curve,812,415,871,415)
    Write-PlotText 'Плавный переход' 893 394 28 $low 1
    Write-PlotText 'Балл непрерывно растёт вместе с входом.' 810 450 23 $grey
    Write-PlotText 'Часть разброса теперь объясняет сама кривая.' 810 485 23 $grey
    Write-PlotText 'Как часто алгоритм принимал три группы' 58 614 31 $ink 1
    $g.FillRectangle($faint,58,678,1434,54)
    Write-PlotText 'Модель' 77 687 23 $ink 1
    Write-Cell 'Повторяемость' 594 687 23 $ink 1
    Write-Cell 'Обе проверки вместе' 1017 687 23 $ink 1
    Write-Cell 'Серий из 256' 1389 687 23 $ink 1
    $titles=@('Три заданных уровня','Плавная кривая на рисунке','Плавные переходы с тем же шумом','Линейная зависимость','Общий гауссов шум','Независимый шум')
    for($i=0;$i -lt 6;$i++){
        $r=$data[$i]
        $br=if($i -eq 0){$high}elseif($i -eq 1){$low}else{$slate}
        $cy=763+$i*48
        Write-PlotText $titles[$i] 76 ($cy-15) 21 $br 1
        Write-Cell (Get-Rate $r.recurrence_rate) 594 ($cy-15) 21 $grey
        $g.FillRectangle($faint,758,($cy-9),396,18)
        $w=[int](396*[double]$r.fire_rate)
        if($w -gt 0){$g.FillRectangle($br,758,($cy-9),$w,18)}
        Write-Cell (Get-Rate $r.fire_rate) 1227 ($cy-15) 21 $br 1
        Write-Cell $r.fire 1389 ($cy-15) 21 $br 1
    }
    Write-PlotText 'Вторая проверка требует, чтобы между соседними группами наблюдения встречались как минимум вдвое реже.' 58 1046 22 $grey
    $h=$real[0]
    if($h.arm -ne 'H' -or $h.agreements -ne '434' -or $h.draws -ne '0'){throw 'Observed row'}
    $g.FillRectangle($faint,58,1111,1434,104)
    Write-PlotText 'В проекции WhAM при сдвиге окна совпали 434 метки из 720. Ни один из 12 наборов не прошёл' 82 1127 24 $ink 1
    Write-PlotText 'проверку повторяемости. Этот опыт не позволяет установить наличие или отсутствие единиц у кашалотов.' 82 1164 24 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's114-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($curve,$level,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
