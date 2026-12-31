$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s94-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1490)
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
function Write-PlotHeader([int]$y,$titles,$positions){
    $g.FillRectangle($faint,63,$y,1452,46)
    for($i=0;$i -lt $titles.Length;$i++){
        Write-Cell $titles[$i] $positions[$i] ($y+6) 21 $slate 1
    }
}





function Get-Percent([double]$x){
    return (100*$x).ToString('0.00',$ru)+'%'
}
$rows=@(Get-DataTable 'bound' | Where-Object { $_.n -eq '60' })
if($rows.Count -ne 6){throw 'bounds'}
try {
    $g.Clear([Drawing.Color]::White)
    Write-PlotText 'ПЕЛЕНГ     /     WHAM     /     S94                                       31 ДЕКАБРЯ 2026     •     МАТЕМАТИЧЕСКАЯ ГРАНИЦА' 78 45 22 $low 1
    Write-PlotText 'Когда непрерывный сигнал выглядит дискретным' 74 100 50 $ink 1
    Write-PlotText 'Два источника дают одинаковые наблюдения, пока у непрерывного источника не встретится промежуточное событие.' 79 183 23 $grey
    Write-PlotText '01    Вероятность, что промежуточных событий не будет' 79 265 31 $ink 1
    Write-PlotText 'Каждое независимое событие попадает между группами с вероятностью 1%.' 80 322 24 $grey
    $x0=172
    $y0=788
    $w=1240
    $h=366
    foreach($v in @(0,25,50,75,100)){
        $y=$y0-[int]($h*$v/100)
        $g.DrawLine($grid,$x0,$y,($x0+$w),$y)
        Write-Cell "$v%" 116 ($y-17) 22 $grey
    }
    foreach($n in @(0,60,120,180,240,300,360)){
        $x=$x0+[int]($w*$n/360)
        $g.DrawLine($grid,$x,($y0-$h),$x,$y0)
        Write-Cell "$n" $x ($y0+12) 22 $grey 1
    }
    $curve=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#006F79'),6)
    for($n=1;$n -le 360;$n++){
        $x=$x0+$w*$n/360
        $prev=$x0+$w*($n-1)/360
        $g.DrawLine($curve,[float]$prev,[float]($y0-$h*[math]::Pow(0.99,($n-1))),[float]$x,[float]($y0-$h*[math]::Pow(0.99,$n)))
    }
    $curve.Dispose()
    $g.DrawLine($goal,($x0+800),($y0-[int]($h*0.05)),($x0+$w),($y0-[int]($h*0.05)))
    foreach($n in @(30,60,299)){
        $x=$x0+[int]($w*$n/360)
        $y=$y0-[int]($h*[math]::Pow(0.99,$n))
        $g.FillEllipse($high,($x-10),($y-10),20,20)
        $label=if($n -eq 299){'299 событий   →   ниже 5%'}else{"$n событий   →   "+(Get-Percent ([math]::Pow(0.99,$n)))}
        if($n -eq 299){Write-PlotText $label ($x-215) ($y-74) 24 $high 1}
        else{Write-PlotText $label ($x+30) ($y-25) 24 $high 1}
    }
    Write-Cell 'Число независимых событий' 790 854 23 $ink 1
    $g.DrawLine($base,80,922,1500,922)
    Write-PlotText '02    Сколько событий нужно для различения двух источников?' 79 958 31 $ink 1
    Write-PlotText 'Цель — распознать 80% случаев с разрывом при доле ложных выводов о разрыве до 5%.' 80 1014 23 $grey
    $g.FillRectangle($faint,80,1090,1420,54)
    $g.FillRectangle($green,80,1204,1420,57)
    Write-PlotText 'Доля промежуточных событий' 100 1100 22 $ink 1
    Write-PlotText 'Вероятность пропуска при 60 событиях' 100 1159 22 $grey
    Write-PlotText 'Необходимый минимум событий' 100 1216 22 $low 1
    for($i=0;$i -lt 6;$i++){
        $x=650+144*$i
        $row=$rows[$i]
        Write-Cell (((100*[double]$row.p).ToString('0.#',$ru))+'%') $x 1099 23 $ink 1
        Write-Cell (Get-Percent $row.miss) $x 1156 23 $grey
        Write-Cell $row.necessary_n $x 1215 24 $low 1
    }
    Write-PlotText 'Достижение минимума не гарантирует успех. Повторные записи тех же событий не увеличивают объём выборки.' 80 1304 22 $ink
    Write-PlotText 'Расчёт по модели выборки. Входные данные S94 не прошли проверку до запуска WhAM.' 80 1381 24 $high 1
    $bmp.Save((Join-Path $PSScriptRoot 's94-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
