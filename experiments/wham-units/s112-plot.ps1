$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s112-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1460)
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





function Get-Row($table,$a,$b){
    $row=@($table|Where-Object { $_.arm -eq $a -and $_.band -eq $b -and $_.task -eq 'I' })
    if($row.Length -ne 1){throw 'Not one row'}
    return $row[0]
}
function Get-Percent($number){
    return (([double]$number)*100).ToString('F1',$ru)+' %'
}
function Get-Number($number){
    return ([double]$number).ToString('N0',$ru)
}
function Write-Rate($number,$x,$y,$brush){
    $g.FillRectangle($faint,$x,($y+9),161,15)
    $w=[int]([double]$number*161)
    if($w -gt 0){$g.FillRectangle($brush,$x,($y+9),$w,15)}
    Write-Cell (Get-Percent $number) ($x+226) $y 23 $ink 1
}
try{
    $g.Clear([System.Drawing.Color]::White)
    $all=Get-DataTable 'summary'
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S112                                  СИНТЕТИЧЕСКИЕ ЗАПИСИ    •    31 ДЕКАБРЯ 2026' 62 32 22 $low 1
    Write-PlotText 'Устойчивый порядок не всегда отражает задержку' 60 89 47 $ink 1
    Write-PlotText 'Сравнивались события одной записи, задержки которых различались более чем на 1 мс.' 64 171 25 $grey
    Write-PlotText 'При обучении значения задержек не использовались. Окно анализа сдвигали на 30 мс.' 64 211 25 $grey
    Write-PlotText '01    Как WhAM упорядочила 16 853 пары событий' 62 288 32 $ink 1
    $h=Get-Row $all 'H' 'broad'
    $x=66
    $i=0
    foreach($key in @('C','R','discordant')){
        $v=[double]$h.$key/[double]$h.pairs
        $width=[int](1446*$v)
        $bg=@($green,$blue,$orange)[$i]
        $label=@('С ростом задержки','В обратном порядке','Порядок менялся')[$i]
        $g.FillRectangle($bg,$x,368,($width-4),140)
        Write-Cell (Get-Percent $v) ($x+$width/2) 378 33 $ink 1
        Write-Cell $label ($x+$width/2) 428 23 $ink 1
        Write-Cell ((Get-Number $h.$key)+' пар') ($x+$width/2) 465 21 $grey
        $x+=$width
        $i++
    }
    Write-PlotText 'Два первых столбца вместе дают 81,0 % устойчивых пар. Если перевернуть всю шкалу, эти столбцы' 64 539 23 $grey
    Write-PlotText 'поменяются местами. Устойчивость останется той же.' 64 577 23 $grey
    Write-PlotText '02    Подходит ли одна ориентация шкалы для разных записей?' 62 663 32 $ink 1
    Write-PlotText 'В разных записях берём по паре событий. Зачёт возможен, если обе пары сохраняют порядок' 64 719 23 $grey
    Write-PlotText 'при сдвиге и обе согласуются с одной ориентацией шкалы задержки.' 64 755 23 $grey
    Write-PlotHeader 825 @('Источник','Устойчивость¹','Между записями²','Наборы ≥ 64 %') @(276,688,1048,1365)
    $i=0
    foreach($arm in @('H','B','D','T','U')){
        $r=Get-Row $all $arm 'broad'
        $y=894+$i*62
        $title=@('WhAM с вычитанием³','WhAM без вычитания','Кодек','Предыдущий интервал','Акустика, четыре полосы')[$i]
        $b=if($i -eq 0){1}else{0}
        Write-PlotText $title 81 $y 24 $ink $b
        Write-Rate $r.pooled_stable 545 $y $low
        Write-Rate $r.X 903 $y $slate
        Write-Cell ($r.successes+' из 24') 1367 $y 24 $ink $b
        $i++
    }
    Write-PlotText '¹ Доля пар с одинаковым порядком в обоих положениях окна.' 65 1215 21 $grey
    Write-PlotText '² Доля согласованных сравнений между разными наборами. В последнем столбце проверка внутри набора.' 65 1255 21 $grey
    Write-PlotText '³ При обучении из признаков четырёх вариантов события вычитали общую часть.' 65 1295 21 $grey
    $g.FillRectangle($faint,63,1357,1452,71)
    Write-PlotText 'Только синтетические записи. У WhAM не обнаружено переносимой шкалы задержки с учётом знака.' 86 1374 24 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's112-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
