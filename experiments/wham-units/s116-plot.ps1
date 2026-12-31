$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s116-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1510,1210)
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
function Get-Value([double]$v){return $v.ToString('+0.000;-0.000;0.000',$ru)}
function Get-Band([string]$name,[int]$i){
    $row=@($bands|Where-Object {$_.arm -eq $name -and [int]$_.band -eq $i})
    if($row.Length -ne 1){throw 'Unexpected bands'}
    return $row[0]
}
try{
    $g.Clear([Drawing.Color]::White)
    $bands=Get-DataTable 'bands'
    $summary=Get-DataTable 'summary'
    $r=@($summary|Where-Object {$_.arm -eq 'H' -and $_.task -eq 'W'})[0]
    Write-PlotText 'ПЕЛЕНГ     /     S116     /     СИНТЕТИЧЕСКИЕ ЗАПИСИ' 55 28 20 $slate 1
    Write-PlotText 'Связь с оценкой WhAM зависит от величины задержки' 52 74 43 $ink 1
    Write-PlotText 'Чтобы исключить объяснение двумя общими порогами, нужна убедительная связь в каждой трети диапазона.' 55 139 24 $grey
    $g.FillRectangle($faint,55,213,1400,60)
    Write-PlotText 'Модуль задержки' 76 227 22 $ink 1
    Write-Cell 'Пар' 378 227 22 $ink 1
    Write-Cell 'Средний балл порядка' 760 227 22 $ink 1
    Write-Cell 'Балл' 1160 227 22 $ink 1
    Write-Cell 'Значение p' 1338 227 22 $ink 1
    foreach($i in -5,-4,-3,-2,-1,0){
        $x=1060+116*$i
        $g.DrawLine($grid,$x,326,$x,557)
        Write-Cell (($i/10).ToString('0.0',$ru)) $x 284 19 $grey
    }
    $g.DrawLine($strong,1060,326,1060,557)
    $names=@('0–1,67 мс','1,67–3,33 мс','3,33–5 мс')
    for($i=0;$i -lt 3;$i++){
        $h=Get-Band 'H' ($i+1)
        $cy=360+81*$i
        $br=if([double]$h.p -gt .0125){$high}else{$low}
        Write-PlotText $names[$i] 76 ($cy-19) 26 $br 1
        Write-Cell $h.pairs 378 ($cy-17) 24 $slate
        $w=[int](-1160*[double]$h.effect)
        $g.FillRectangle($br,(1060-$w),($cy-15),$w,30)
        Write-Cell (Get-Value $h.effect) 1160 ($cy-17) 24 $br 1
        Write-Cell (([double]$h.p).ToString('0.00000',$ru)) 1338 ($cy-17) 24 $br 1
    }
    Write-PlotText 'Сравниваются пары одного знака при двух положениях окна. Отрицательный балл означает, что большей' 55 583 23 $grey
    Write-PlotText 'задержке по модулю чаще соответствует меньшая оценка. В нижней трети p превышает порог 0,0125.' 55 619 23 $grey
    Write-PlotText 'Как выбор измерения меняет связь внутри групп' 52 710 34 $ink 1
    Write-PlotText 'Для тех же групп событий поочерёдно меняем только способ сравнения величин задержки.' 55 770 23 $grey
    $labels=@('Ранги акустической оценки¹','Ранги истинных задержек¹','Точный модуль задержки')
    $values=@($r.U,$r.R,$r.M)
    for($i=0;$i -lt 3;$i++){
        $cx=280+472*$i
        $g.FillRectangle($faint,($cx-225),835,451,121)
        Write-Cell $labels[$i] $cx 851 22 $slate 1
        Write-Cell (Get-Value $values[$i]) $cx 892 35 $ink 1
    }
    Write-PlotText '¹ Для первых двух оценок берём расстояние до середины ряда из 30 событий. В третьей используем физический ноль.' 55 978 21 $grey
    $g.FillRectangle($faint,55,1056,1400,114)
    Write-PlotText 'Эти наблюдения оставляют открытой возможность трёх уровней с неизвестными границами.' 79 1076 24 $ink 1
    Write-PlotText 'Четырёхуровневый контроль прошёл все три проверки. По их результатам нельзя доказать непрерывность.' 79 1118 23 $ink
    $bmp.Save((Join-Path $PSScriptRoot 's116-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
