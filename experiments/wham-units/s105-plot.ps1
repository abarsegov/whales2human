$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s105-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1540)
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





function Format-Rate([string]$n) {return (100*[double]$n).ToString("F1",$ru)+' %'}
function Write-Interval([int]$x,[int]$y,$v){
    $a=[double]$v.power_lo
    $b=[double]$v.power_hi
    if($v.power_80 -eq 'achievable'){$c=$low;$bg=$green}
    elseif($v.power_80 -eq 'unresolved'){$c=$purple;$bg=$soft}
    else{$c=$ink;$bg=$faint}
    $g.FillRectangle($bg,($x-112),$y,224,77)
    $label=(100*$a).ToString('F1',$ru)+'–'+(100*$b).ToString('F1',$ru)+' %'
    Write-Cell $label $x ($y+5) 24 $c 1
    $g.DrawLine($weak,($x-94),($y+56),($x+94),($y+56))
    $g.FillRectangle($c,($x-94+[int](188*$a)),($y+49),[Math]::Max(3,[int](188*($b-$a))),14)
    $g.DrawLine($goal,($x+56),($y+44),($x+56),($y+68))
}
try{
    $g.Clear([System.Drawing.Color]::White)
    $all=Get-DataTable 'results'
    if($all.Length -ne 20){throw 'Expected 20 rows'}
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S105                           СИНТЕТИЧЕСКИЕ ЗАПИСИ     •     31 ДЕКАБРЯ 2026' 62 32 22 $low 1
    Write-PlotText 'Как отличить скачок от плавного перехода' 60 85 52 $ink 1
    Write-PlotText 'Два процесса имеют одинаковые распределения задержек и одинаковые корреляции соседних событий.' 64 163 25 $grey
    Write-PlotText 'Известны оба закона, все 30 событий каждой записи и нулевая точка отсчёта.' 64 201 25 $grey
    Write-PlotText '01    Что можно узнать по одной записи' 62 272 34 $ink 1
    Write-PlotText 'Оптимальная точность при равновероятных законах. Угадать случайно можно в 50 % случаев.' 64 328 24 $grey
    $arms=@('E','R','F','Z','B')
    $names=@('Точные задержки','Шаг 62,5 мкс','Знак и метка малой задержки','Знак скрыт у малых задержек','Только знак')
    foreach($tick in @(50,60,70,80)){
        $x=562+($tick-50)*25
        Write-Cell ($tick.ToString()+' %') $x 380 21 $grey
        $g.DrawLine($grid,$x,415,$x,683)
    }
    for($i=0;$i -lt 5;$i++){
        $v=$all|Where-Object {$_.channel -eq $arms[$i] -and $_.paths -eq '1'}
        $y=426+54*$i
        $end=562+[int](2500*([double]$v.single-0.5))
        $a=562+[int](2500*([double]$v.single_lo-0.5))
        $b=562+[int](2500*([double]$v.single_hi-0.5))
        Write-PlotText $names[$i] 69 $y 25 $ink
        $g.FillRectangle($blue,562,($y+4),($end-562),24)
        $g.DrawLine($strong,$a,($y+16),$b,($y+16))
        $g.FillEllipse($low,($end-8),($y+8),16,16)
        Write-Cell (Format-Rate $v.single) 1422 $y 25 $low 1
    }
    Write-PlotText 'Малой считается задержка в пределах ±125 мкс. Усы показывают одновременные 99%-е интервалы.' 64 703 22 $grey
    Write-PlotText '02    Как часто удастся обнаружить скачок при ложной тревоге до 5 %' 62 772 33 $ink 1
    Write-PlotText 'В каждой группе все независимые записи порождены одним законом. Цель — обнаружение в 80 % случаев.' 64 829 24 $grey
    $centers=@(660,900,1140,1380)
    Write-PlotHeader 890 @('Измерение','1 запись','4 записи','16 записей','48 записей') @(263,660,900,1140,1380)
    for($i=0;$i -lt 5;$i++){
        $y=946+$i*85
        Write-PlotText $names[$i] 72 ($y+20) 25 $ink
        for($j=0;$j -lt 4;$j++){
            $n=@('1','4','16','48')[$j]
            $v=$all|Where-Object {$_.channel -eq $arms[$i] -and $_.paths -eq $n}
            Write-Interval $centers[$j] $y $v
        }
    }
    $g.FillRectangle($green,70,1393,28,28)
    Write-PlotText 'Цель достижима' 112 1389 22 $ink 1
    $g.FillRectangle($soft,356,1393,28,28)
    Write-PlotText 'Ответ не определён' 396 1389 22 $ink 1
    $g.FillRectangle($faint,683,1393,28,28)
    Write-PlotText 'Ниже цели' 724 1389 22 $ink 1
    $g.DrawLine($goal,970,1393,970,1421)
    Write-PlotText '80 % на шкале от 0 до 100 %' 992 1389 22 $ink 1
    Write-PlotText 'Интервалы учитывают погрешность симуляции. Это ориентир для двух заданных законов, без полевых данных.' 64 1463 22 $grey
    $bmp.Save((Join-Path $PSScriptRoot 's105-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
