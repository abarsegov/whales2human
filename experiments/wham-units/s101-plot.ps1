$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s101-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1390)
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





function Format-Value([double]$v,[int]$n=3){
    return $v.ToString("F$n",$ru).Replace('-','−')
}
function Write-Dot([int]$x,[int]$y,$brush){
    $g.FillEllipse($brush,$x-10,$y-10,20,20)
    $g.DrawEllipse($halo,$x-10,$y-10,20,20)
}
try {
    $g.Clear([Drawing.Color]::White)
    $rows=@(Get-DataTable 'summary' | Where-Object { $_.arm -in @('H','D') })
    if($rows.Count -ne 4){throw 'Expected four rows'}
    Write-PlotText 'ПЕЛЕНГ     /     WhAM     /     S101                                         СИНТЕТИЧЕСКИЕ ЗАПИСИ S99     •     31 ДЕКАБРЯ 2026' 64 36 22 $low 1
    Write-PlotText 'Сдвиг на 30 мс меняет признаки предсказуемо' 61 83 50 $ink 1
    Write-PlotText 'Те же события в двух положениях. Задержки импульсов выбраны независимо.' 65 161 28 $grey
    Write-PlotText 'На каждой из двух серий проверен прогноз, обученный на другой серии.' 65 201 28 $grey
    Write-PlotText '1     Насколько прогноз совпал с измерением после сдвига' 63 275 33 $ink 1
    Write-Dot 82 353 $high
    Write-PlotText 'Сдвиг пропущен' 103 333 25 $high 1
    Write-Dot 401 353 $low
    Write-PlotText 'Сдвиг учтён' 422 333 25 $low 1
    Write-PlotText 'Медиана корреляций по 24 записям' 786 333 25 $grey
    Write-PlotHeader 393 @('Источник','Серия','−0,25','0','0,25','0,50','0,75','1','Изменение¹','Успехи²') @(158,305,437,572,707,842,977,1112,1282,1440)
    foreach($x in @(437,572,707,842,977,1112)){
        $pen=if($x -eq 572){$base}else{$grid}
        $g.DrawLine($pen,$x,440,$x,679)
    }
    $labels=@('WhAM','WhAM','Кодек','Кодек')
    for($i=0;$i -lt 4;$i++){
        $r=$rows[$i]
        $y=469+60*$i
        Write-Cell $labels[$i] 158 ($y-19) 26 $ink 1
        Write-Cell ([string](1+[int]$r.fold)) 305 ($y-19) 26 $grey
        $a=[int](572+540*[double]$r.ignored)
        $b=[int](572+540*[double]$r.shifted)
        $g.DrawLine($strong,$a,$y,$b,$y)
        Write-Dot $a $y $high
        Write-Dot $b $y $low
        $g.FillRectangle([Drawing.Brushes]::White,$a+18,$y-19,95,38)
        $g.FillRectangle([Drawing.Brushes]::White,$b-110,$y-19,90,38)
        Write-Cell (Format-Value $r.ignored) ($a+67) ($y-18) 24 $high 1
        Write-Cell (Format-Value $r.shifted) ($b-64) ($y-18) 24 $low 1
        Write-Cell (Format-Value $r.difference) 1282 ($y-18) 25 $ink
        Write-Cell ($r.success+'/24') 1440 ($y-18) 25 $ink 1
    }
    Write-PlotText '¹ Корреляция между предсказанным и измеренным изменениями.   ² Выполнены все четыре условия.' 66 694 22 $grey
    Write-PlotText 'В двух акустических контролях сдвиг не менял признаки. Корреляция изменений для них не определена.' 66 730 22 $grey
    Write-PlotText '2     Насколько ослабло чередование после вычитания прогноза' 63 806 33 $ink 1
    Write-PlotText 'Для WhAM в каждой серии требовалось снижение среднего L хотя бы на 0,075 и спад в 17 записях из 24.' 64 867 24 $grey
    Write-PlotHeader 923 @('Источник','Серия','L до','L после','Снижение L','Записей со спадом','Объяснено³') @(158,305,457,630,851,1134,1405)
    for($i=0;$i -lt 4;$i++){
        $r=$rows[$i]
        $y=982+56*$i
        $b1=if([double]$r.drop -lt .075){$high}else{$low}
        $b2=if([int]$r.drop_wins -lt 17){$high}else{$low}
        Write-Cell $labels[$i] 158 $y 25 $ink 1
        Write-Cell ([string](1+[int]$r.fold)) 305 $y 25 $grey
        Write-Cell (Format-Value $r.orig) 457 $y 25 $ink
        Write-Cell (Format-Value $r.residual) 630 $y 25 $ink
        Write-Cell (Format-Value $r.drop) 851 $y 25 $b1 1
        Write-Cell ($r.drop_wins+'/24') 1134 $y 25 $b2 1
        Write-Cell ((Format-Value (100*[double]$r.explained) 1)+' %') 1405 $y 25 $ink
    }
    Write-PlotText '³ Доля энергии одной проекции, которую объясняет фаза сетки. Для кодека сравнение описательное.' 65 1214 22 $grey
    $g.FillRectangle($orange,63,1274,1452,79)
    Write-PlotText 'В первой серии WhAM оба порога снижения не достигнуты. Причина чередования остаётся открытой.' 87 1294 25 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's101-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
