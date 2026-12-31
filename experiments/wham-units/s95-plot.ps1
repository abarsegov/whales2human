$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s95-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1500)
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





$rows=@(Get-DataTable 'pairs')
$t=@(Get-DataTable 'summary')
$data=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 's95-result.json') | ConvertFrom-Json
if($rows.Count -ne 480 -or $t.Count -ne 8){throw 'input'}
$names=@('Исходный расчёт','Только среднее','Только энергия','Обе суммы')
try {
    $g.Clear([Drawing.Color]::White)
    Write-PlotText 'ПЕЛЕНГ     /     WHAM     /     S95                                      31 ДЕКАБРЯ 2026     •     ЧИСЛЕННАЯ ПРОВЕРКА' 78 43 23 $low 1
    Write-PlotText 'Почему сдвиг меняет одни и те же отсчёты?' 74 96 51 $ink 1
    Write-PlotText 'Внутренний фрагмент перемещён на 30 мс. Сравниваем отсчёты после совмещения. Данные синтетические.' 79 178 24 $grey
    Write-PlotText '01    Что происходит, когда отсчёт почти равен среднему?' 80 270 32 $ink 1
    Write-PlotText 'В каждой строке те же 24 специальных примера. Каждая ячейка — одна пара положений.' 80 326 23 $grey
    $g.FillRectangle($low,89,410,22,22)
    Write-PlotText 'Полное совпадение' 128 403 23 $ink
    $g.FillRectangle($blue,472,410,22,22)
    Write-PlotText 'В пределах допуска' 511 403 23 $ink
    $g.FillRectangle($high,860,410,22,22)
    Write-PlotText 'Нарушение допуска' 899 403 23 $ink
    Write-Cell 'Нарушений' 1407 403 21 $high 1
    for ($j=0;$j -lt 4;$j++){
        $z=$t[$j+4]
        $part=@($rows|Where-Object { $_.group -eq 'stress' -and $_.mode -eq $z.mode }|Sort-Object {[int]$_.i})
        if ($part.Count -ne 24){throw 'pair count'}
        $y=479+65*$j
        Write-PlotText $names[$j] 82 $y 25 $ink 1
        for ($i=0;$i -lt 24;$i++){
            $col=if([int]$part[$i].failed){$high}elseif([int]$part[$i].bits){$blue}else{$low}
            $g.FillRectangle($col,(390+38*$i),($y+1),32,32)
        }
        Write-Cell ($z.failed+' / 24') 1407 ($y-2) 26 $ink 1
    }
    Write-PlotText ('Влияние среднего удалось выделить по всем условиям в '+$data.stress.isolated+' из 24 пар. Эти примеры специально усиливают ошибку.') 81 768 22 $grey
    $g.DrawLine($base,80,843,1497,843)
    Write-PlotText '02    Что видно на 96 обычных синтетических записях?' 80 885 32 $ink 1
    $g.FillRectangle($faint,80,973,1415,56)
    Write-PlotText 'Точное суммирование' 101 987 22 $ink 1
    foreach ($item in @(@('Полное совпадение',610),@('В пределах допуска',960),@('Нарушение допуска',1317))){
        Write-Cell $item[0] $item[1] 987 22 $ink 1
    }
    for ($j=0;$j -lt 4;$j++){
        $z=$t[$j]
        $y=1049+58*$j
        Write-PlotText $names[$j] 100 $y 24 $ink
        Write-Cell $z.bitwise 610 $y 25 $low 1
        Write-Cell ([string](96-[int]$z.bitwise-[int]$z.failed)) 960 $y 25 $grey 1
        Write-Cell $z.failed 1317 $y 25 $high 1
    }
    Write-PlotText 'Допуск требует абсолютной разницы не более 0,0000001 и расхождения не более чем на один шаг округления float32.' 81 1320 22 $grey
    Write-PlotText 'Проверка относится к подготовке входа. Модель WhAM в этой серии не запускалась.' 81 1403 25 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's95-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
