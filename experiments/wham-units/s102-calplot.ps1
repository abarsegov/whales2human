$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s102-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1230)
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





function Format-Rate([double]$x){
    return (100*$x).ToString('F2',$ru)+' %'
}
function Write-Bar($v,[int]$x,[int]$y,[int]$width,[double]$limit,[double]$max,$brush){
    $g.FillRectangle($faint,$x,$y,$width,14)
    $g.FillRectangle($brush,$x,$y,[int]($width*$v.rate/$max),14)
    $u=$x+[int]($width*$v.lo/$max)
    $t=$x+[int]($width*$v.hi/$max)
    $z=$x+[int]($width*$limit/$max)
    $g.DrawLine($goal,$z,$y-12,$z,$y+27)
    $g.DrawLine($strong,$u,$y+7,$t,$y+7)
    $g.DrawLine($strong,$u,$y-2,$u,$y+16)
    $g.DrawLine($strong,$t,$y-2,$t,$y+16)
    Write-Cell (Format-Rate $v.rate) ($x+$width+79) ($y-15) 26 $brush 1
}
try {
    $g.Clear([Drawing.Color]::White)
    $d=Get-Content -LiteralPath (Join-Path $PSScriptRoot 's102-calibration.json') -Raw | ConvertFrom-Json
    Write-PlotText 'ПЕЛЕНГ      /      S102      •      ПРОВЕРКА КАЛИБРОВКИ                                  31 ДЕКАБРЯ 2026' 63 36 22 $low 1
    Write-PlotText 'Как выбор нуля влияет на обнаружение скачка' 61 86 50 $ink 1
    Write-PlotText 'В каждом опыте 48 записей по 30 событий. Все задержки известны без ошибки.' 64 170 28 $grey
    Write-PlotText 'Одно правило проверено на двух процессах с одинаковыми корреляциями между соседями.' 64 212 27 $grey
    Write-PlotText 'Калибровка' 64 307 28 $ink 1
    Write-PlotText 'Обнаружение скачка' 532 307 27 $low 1
    Write-PlotText 'Ложная тревога' 1096 307 27 $high 1
    Write-PlotText 'Ось от 0 до 100 %' 533 354 22 $grey
    Write-PlotText 'Ось от 0 до 6 %' 1098 354 22 $grey
    $names=@('Точная шкала','Известный ноль','Общая шкала','Своя шкала для каждой записи')
    $details=@('Известны ноль и масштаб','Масштаб по максимуму модуля','Крайние значения всего опыта','Крайние значения 30 событий')
    $keys=@('P','V','M','R')
    for($i=0;$i -lt 4;$i++){
        $k=$keys[$i]
        $y=451+115*$i
        $g.DrawLine($grid,65,$y-45,1510,$y-45)
        Write-PlotText $names[$i] 64 ($y-28) 25 $ink 1
        Write-PlotText $details[$i] 64 ($y+13) 22 $grey
        Write-Bar $d.G.group.$k 539 $y 376 .8 1 $low
        Write-Bar $d.S.group.$k 1103 $y 268 .05 .06 $high
    }
    $g.DrawLine($grid,65,866,1510,866)
    $g.DrawLine($goal,77,898,77,933)
    Write-PlotText 'Пороги — от 80 % обнаружений и до 5 % ложных тревог. Засечки показывают доверительные интервалы.' 105 897 23 $grey
    Write-PlotText 'Для каждого процесса выполнено 16 384 опыта. Совместный уровень доверия для восьми долей — 99 %.' 65 946 23 $grey
    $g.FillRectangle($blue,64,1016,1450,150)
    Write-PlotText 'При калибровке каждой записи по её краям правило пропустило более 98 % скачков.' 88 1038 28 $ink 1
    Write-PlotText 'Опыт проверяет правило на идеальных синтетических задержках. Признаки WhAM здесь не использованы.' 88 1096 23 $ink
    $bmp.Save((Join-Path $PSScriptRoot 's102-calibration.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
