$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s124-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1260)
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
function Format-Rate([double]$x){return ($x*100).ToString('0.0',$ru)+' %'}
try{
    $g.Clear([Drawing.Color]::White)
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S124                                  СИНТЕТИЧЕСКИЕ ДАННЫЕ     •     31.12.2026' 57 30 21 $low 1
    Write-PlotText 'Даже за пределами 1 мс ошибки зависят от задержки' 54 72 44 $ink 1
    Write-PlotText '1  /  Архив WhAM   •   Знак задержки между группами частотных полос' 57 161 29 $ink 1
    Write-PlotText 'Наблюдения из одной синтетической выборки. Ответ засчитывался при совпадении шести измерений.' 59 207 23 $grey
    Write-PlotText 'Задержка' 62 275 22 $grey 1
    Write-Cell 'Всего' 307 275 22 $grey 1
    Write-Cell 'Доля событий' 642 275 22 $grey 1
    Write-Cell 'Верно' 963 275 22 $low 1
    Write-Cell 'Ошибка' 1093 275 22 $high 1
    Write-Cell 'Пропуск' 1237 275 22 $slate 1
    Write-Cell 'Точность¹' 1416 275 22 $ink 1
    $i=0
    foreach($r in (Get-DataTable 'outer')){
        $y=332+$i*72
        $g.DrawLine($grid,61,$y-13,1518,$y-13)
        Write-PlotText ('('+([int]$r.lo_us/1000)+' – '+([int]$r.hi_us/1000)+'] мс') 62 $y 25 $ink
        Write-Cell $r.total 307 $y 25 $ink 1
        $w=500.0/[int]$r.total
        $g.FillRectangle($blue,392,$y,500,34)
        $g.FillRectangle($low,392.0,$y,($w*[int]$r.correct),34.0)
        $g.FillRectangle($high,(392+$w*[int]$r.correct),$y,($w*[int]$r.wrong),34.0)
        Write-Cell $r.correct 963 $y 25 $low 1
        Write-Cell $r.wrong 1093 $y 25 $high 1
        Write-Cell $r.missing 1237 $y 25 $slate 1
        Write-Cell (Format-Rate $r.accuracy) 1416 $y 24 $ink 1
        $i++
    }
    Write-PlotText '¹ Доля верных среди ответов. Гипотеза об одинаковых частотах ошибок и пропусков от 1 до 5 мс отвергнута.' 59 472 22 $grey
    $g.FillRectangle($faint,45,543,1490,610)
    Write-PlotText '2  /  Отдельная симуляция   •   Удаётся ли отличить резкий переход от плавного?' 66 562 29 $ink 1
    Write-PlotText '1 024 эксперимента по 48 пар. В каждом известны точные модули задержек. Знаки могут быть искажены.' 68 614 23 $grey
    $data=Get-DataTable 'power'
    $names=@{E='Точные знаки';M='Только пропуски';F='Только ошибки';B='Ошибки и пропуски';A='То же, только соседние пары';U='По частотам ошибок акустики'}
    foreach($q in (0,20,40,60,80,100)){
        $x=505+7*$q
        $pen=if($q -eq 80){$goal}else{$base}
        $br=if($q -eq 80){$high}else{$grey}
        Write-Cell ($q.ToString()+' %') $x 681 19 $br 1
        $g.DrawLine($pen,$x,719,$x,1066)
    }
    Write-Cell 'Доля успехов' 1376 680 21 $grey 1
    $i=0
    foreach($a in @('E','U','M','F','B','A')){
        $r=$data|Where-Object {$_.method -eq $a -and $_.target -eq 'GS'}
        $y=743+60*$i
        $center=505+700*[double]$r.rate
        $left=505+700*[double]$r.low
        $right=505+700*[double]$r.high
        $br=if($a -eq 'B'){$high}elseif($a -in @('E','U')){$low}else{$slate}
        Write-PlotText $names[$a] 72 ($y-17) 23 $br 1
        $g.FillRectangle($br,$left,($y-2),($right-$left),4)
        $g.FillRectangle($br,($left-1),($y-9),3,18)
        $g.FillRectangle($br,($right-1),($y-9),3,18)
        $g.FillEllipse($br,($center-9),($y-9),18,18)
        Write-Cell (Format-Rate $r.rate) 1376 ($y-19) 26 $br 1
        $i++
    }
    Write-PlotText 'Отрезки показывают одновременные 99%-е интервалы. Требование к нижней границе отмечено пунктиром.' 69 1096 21 $grey
    Write-PlotText 'Симуляция не воспроизводит найденную зависимость ошибок. Её результаты нельзя приписывать WhAM.' 56 1187 24 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's124-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
