$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s99-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1610)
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





$curves=@(Get-DataTable 'curves' | Where-Object { [Math]::Abs([double]$_.ms) -le 0.5 })
if($curves.Count -ne 201){throw 'curves'}
function Write-LawCurve([string]$name,$brush){
    $pen=[Drawing.Pen]::new($brush,5)
    $pen.StartCap=[Drawing.Drawing2D.LineCap]::Round
    $pen.EndCap=[Drawing.Drawing2D.LineCap]::Round
    try{
        $last=$null
        foreach($row in $curves){
            $ms=[double]$row.ms
            $px=[float](802+1310*$ms)
            $py=[float](555-195*[double]$row.$name)
            if ($name -eq 'G' -and $ms -eq 0){$last=$null;continue}
            if ($null -ne $last){$g.DrawLine($pen,[float]$last.x,[float]$last.y,$px,$py)}
            $last=@{x=$px;y=$py}
        }
    }finally{$pen.Dispose()}
}
function Write-LawKey([string]$label,[int]$x,$brush){
    $g.FillRectangle($brush,$x,316,40,6)
    Write-PlotText $label ($x+53) 301 23 $ink 1
}
try{
    $g.Clear([Drawing.Color]::White)
    Write-PlotText 'ПЕЛЕНГ     /     WHAM     /     S99                                    СИНТЕТИЧЕСКАЯ ПРОВЕРКА     •     31 ДЕКАБРЯ 2026 UTC' 63 32 20 $slate 1
    Write-PlotText 'Можно ли распознать резкий переход?' 61 78 49 $ink 1
    Write-PlotText 'Задержки во всех трёх процессах распределены равномерно. Корреляция соседних задержек равна −0,60.' 64 151 24 $grey
    Write-PlotText '1     Средний знак следующей задержки при известной текущей' 62 216 32 $ink 1
    Write-LawKey 'G   Резкий переход' 151 $high
    Write-LawKey 'S   Плавный с теми же корреляциями' 530 $low
    Write-LawKey 'C   Плавный с AR(1)' 1104 $purple
    for($t=-2;$t -le 2;$t++){
        $y=[int](555-97.5*$t)
        $g.DrawLine($grid,147,$y,1457,$y)
        Write-Cell (($t/2).ToString('F1',$ru)) 98 ($y-16) 21 $grey
    }
    for($i=-5;$i -le 5;$i++){
        $x=802+131*$i
        $g.DrawLine($grid,$x,360,$x,750)
        Write-Cell (($i/10).ToString('F1',$ru)) $x 768 20 $grey
    }
    $g.DrawLine($base,802,360,802,750)
    $g.DrawLine($base,147,555,1457,555)
    Write-LawCurve 'C' $purple
    Write-LawCurve 'S' $low
    Write-LawCurve 'G' $high
    Write-Cell 'Текущая задержка, мс   ·   увеличенная область около нуля' 802 812 23 $slate 1
    Write-PlotText 'У G и S также совпадает корреляция знаков (−0,80), хотя только у G есть скачок в нуле.' 64 871 25 $ink 1
    $sums=@(Get-DataTable 'summary')
    $pairs=@(Get-DataTable 'comparisons')
    Write-PlotText '2     Что переносится на другие записи' 62 954 32 $ink 1
    Write-PlotText 'В ячейках показана разность Q между двумя мерами чередования для каждой из двух проверочных частей.' 64 1016 23 $grey
    $xs=@(230,526,807,1088,1369)
    Write-PlotHeader 1076 @('Признаки','G   Резкий','S   Плавный','C   С AR(1)','I   Независимый') $xs
    $arms=@('H','D','J','K','U','T','L0')
    $names=@('WhAM, пики WhAM','Кодек, пики WhAM','WhAM, пики энергии','Кодек, пики энергии','Задержки в 4 полосах','Интервалы между пиками','Задержки генератора')
    for($i=0;$i -lt 7;$i++){
        $y=1137+47*$i
        $a=$arms[$i]
        if($i -eq 0){$g.FillRectangle($blue,63,($y-4),1452,40)}
        if($i -eq 6){$g.FillRectangle($faint,63,($y-4),1452,40)}
        Write-PlotText $names[$i] 79 $y 21 $ink 1
        for($j=0;$j -lt 4;$j++){
            $p='GSCI'[$j].ToString()
            $rows=@($sums|Where-Object {$_.arm -eq $a -and $_.panel -eq $p} |Sort-Object fold)
            if($rows.Count -eq 0){Write-Cell '—' $xs[1+$j] $y 23 $grey;continue}
            if($rows.Count -ne 2){throw 'record'}
            $label=($rows|ForEach-Object {([double]$_.Q).ToString('+0.000;-0.000;0.000',$ru)}) -join '   /   '
            $brush=if($j -eq 0){$high}elseif($j -eq 1){$low}elseif($j -eq 2){$purple}else{$slate}
            Write-Cell $label $xs[1+$j] $y 22 $brush 1
        }
    }
    Write-PlotText 'Q — чередование знаков минус чередование самих значений. Положительная разность возможна и без скачка.' 64 1495 22 $ink 1
    Write-PlotText 'В каждой части 24 записи на условие. Два положения окна относятся к одним и тем же событиям.' 64 1546 22 $grey
    $bmp.Save((Join-Path $PSScriptRoot 's99-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
