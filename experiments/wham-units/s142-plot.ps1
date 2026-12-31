$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s142-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1600,1420)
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
$white=New-PlotBrush '#FFFFFF'
$neutral=New-PlotBrush '#94A8B7'
function Format-Ms([double]$v){return $v.ToString('0.000',$ru)}
function Write-Range([string]$title,[string]$detail,$values,[int]$y,$brush){
    $lo=[double]($values | Measure-Object -Minimum).Minimum
    $hi=[double]($values | Measure-Object -Maximum).Maximum
    $x=[int](589+1650*$lo)
    $end=[int](589+1650*$hi)
    Write-PlotText $title 65 ($y-32) 26 $ink 1
    Write-PlotText $detail 65 ($y+3) 21 $grey
    $g.FillRectangle($blue,589,$y-5,$x-589,10)
    $g.FillRectangle($brush,$x,$y-6,[Math]::Max(1,$end-$x),12)
    $g.FillEllipse($brush,$x-8,$y-8,16,16)
    $g.FillEllipse($brush,$end-8,$y-8,16,16)
    $label=(100*$lo).ToString('0.0',$ru)+'–'+(100*$hi).ToString('0.0',$ru)+' %'
    Write-PlotText $label ($end+21) ($y-17) 25 $brush 1
}
try{
    $g.Clear([Drawing.Color]::White)
    $s=@(Get-DataTable 'summary' | Where-Object { $_.left -eq $_.right })
    $h=@($s | Where-Object { $_.method -eq 'H' })
    $ac=@($s | Where-Object { $_.method -eq 'U' })
    $w=@(Get-DataTable 'clocks' | Where-Object { $_.method -eq 'H' -and $_.view -in @('A0A30','F0F30') })
    $same=@($w | Where-Object { $_.left -eq $_.right })
    $other=@($w | Where-Object { $_.left -ne $_.right })
    if($h.Count -ne 2 -or $same.Count -ne 4 -or $other.Count -ne 4){throw 'rows'}
    Write-PlotText 'ПЕЛЕНГ    /    S142      •      WhAM, hook 9      /      синтетические записи' 51 30 24 $low 1
    Write-PlotText 'Какие импульсы остаются соседями?' 48 78 55 $ink 1
    Write-PlotText 'Для каждого импульса выбраны три самых близких по вектору среди остальных 29 в той же записи.' 53 169 26 $grey
    Write-PlotText 'Доля совпавших связей WhAM' 51 247 34 $ink 1
    Write-PlotText 'Диапазон по условиям, %' 1042 257 23 $grey
    for($i=0;$i -le 5;$i++){
        $x=589+165*$i
        $g.DrawLine($base,$x,359,$x,754)
        Write-Cell ([string]($i*10)) $x 316 22 $grey
    }
    Write-Range 'Та же запись' 'Только сдвиг окна на 30 мс' @($same | ForEach-Object {[double]$_.raw}) 401 $slate
    Write-Range 'Общие акустические условия' 'Разные задержки, сдвиг окна на 30 мс' @($other | ForEach-Object {[double]$_.raw}) 501 $purple
    Write-Range 'Та же последовательность задержек' 'Меняются ритм, фазы, уровни и шум' @($h | ForEach-Object {[double]$_.raw}) 601 $low
    Write-Range 'Несвязанные последовательности' 'Порядковые номера сохранены' @($h | ForEach-Object {[double]$_.raw_null}) 701 $grey
    Write-PlotText 'Первые две строки показывают разброс по двум воспроизведениям и группам, последние две — по группам.' 55 782 21 $grey
    Write-PlotText 'Строки различаются по нескольким условиям. Длины отрезков не являются доверительными интервалами.' 55 818 21 $grey
    $g.FillRectangle($faint,54,891,1490,345)
    Write-PlotText 'Повторяемость при новом звучании' 77 915 32 $ink 1
    Write-PlotText 'Совпадения связей, %' 77 978 21 $grey
    Write-Cell 'WhAM' 692 973 24 $low 1
    Write-Cell 'Несвязанные' 904 973 23 $grey 1
    Write-Cell 'Акустика' 1165 973 24 $purple 1
    Write-Cell 'Несвязанные' 1387 973 23 $grey 1
    foreach($i in 0,1){
        $y=1032+69*$i
        $name=if($i -eq 0){'B  ·  Баланс по интервалам задержки'}else{'I   ·  Равномерные задержки'}
        Write-PlotText $name 78 $y 24 $ink 1
        Write-Cell ((100*[double]$h[$i].raw).ToString('0.00',$ru)) 692 $y 25 $low 1
        Write-Cell ((100*[double]$h[$i].raw_null).ToString('0.00',$ru)) 904 $y 25 $grey
        Write-Cell ((100*[double]$ac[$i].raw).ToString('0.00',$ru)) 1165 $y 25 $purple 1
        Write-Cell ((100*[double]$ac[$i].raw_null).ToString('0.00',$ru)) 1387 $y 25 $grey
    }
    Write-PlotText 'Акустика — четыре частотные полосы исходного сигнала. В каждой группе 720 импульсов в 12 сериях.' 79 1176 22 $grey
    Write-PlotText 'После поправки на популярность соседей выигрыш WhAM составил 0,0070 и 0,0138.' 55 1284 28 $ink 1
    Write-PlotText 'В обеих группах он ниже заранее заданного порога 0,0200. Задержки взяты из непрерывных распределений.' 55 1342 25 $ink
    $bmp.Save((Join-Path $PSScriptRoot 's142-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($white,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$neutral)+@($fonts.Values)){$v.Dispose()}
}
