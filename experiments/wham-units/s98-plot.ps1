$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s98-'+$name+'.csv'))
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





$z=@(Get-DataTable 'draws'|Where-Object {$_.panel -eq 'G' -and $_.arm -eq 'H'}|Sort-Object @{Expression={[double]$_.low}})
$t=@(Get-DataTable 'summary')
if ($z.Count -ne 24 -or $t.Count -ne 24){throw 'draws'}
try{
    $g.Clear([Drawing.Color]::White)
    Write-PlotText 'ПЕЛЕНГ     /     WHAM     /     S98                                    СИНТЕТИЧЕСКАЯ ПРОВЕРКА     •     31 ДЕКАБРЯ 2026 UTC' 63 36 20 $slate 1
    Write-PlotText 'Насколько широким может быть разрыв?' 60 82 49 $ink 1
    Write-PlotText 'Оптимизатор знает верный знак всех 90 событий. Для каждой исходной записи он ищет своё направление.' 63 158 25 $grey
    Write-PlotText '1     Лучший возможный разрыв в признаках WhAM' 62 227 33 $ink 1
    Write-PlotText 'Две раздельные группы. Для каждой серии показан меньший из двух максимумов в долях исходного размаха.' 64 282 23 $grey
    $g.FillRectangle($faint,132,359,1362,340)
    for($i=0;$i -le 5;$i++){
        $y=699-68*$i
        $g.DrawLine($grid,132,$y,1494,$y)
        Write-PlotText (($i/10).ToString('F1',$ru)) 65 ($y-17) 22 $slate
    }
    for($i=0;$i -lt 24;$i++){
        $r=$z[$i]
        $x=146+56*$i
        $value=[double]$r.low
        $height=[int]($value*680)
        $brush=if($value -ge .4){$low}else{$slate}
        $g.FillRectangle($brush,$x,(699-$height),37,$height)
        Write-Cell ('{0:d2}' -f [int]$r.draw) ($x+18) 712 18 $grey
    }
    $g.DrawLine($goal,132,427,1494,427)
    Write-PlotText 'Порог 0,40' 154 379 24 $high 1
    Write-Cell (([double]$z[-1].low).ToString('F3',$ru)) 1452 361 21 $low 1
    Write-PlotText 'Номер серии. В 23 из 24 серий порог недостижим хотя бы для одной исходной записи.' 126 766 23 $ink 1
    Write-PlotText '2     В скольких сериях из 24 выполнено условие' 62 844 33 $ink 1
    Write-Cell 'Знаки разделимы' 674 917 24 $slate 1
    Write-Cell 'Разрыв не меньше 0,40' 1223 917 24 $low 1
    $xs=@(225,499,677,855,1049,1227,1405)
    Write-PlotHeader 961 @('Признаки','Группы','Замены','Сплошной','Группы','Замены','Сплошной') $xs
    $a=@('H','H4','D','D4','U','T')
    $labels=@('WhAM, все 29 направлений','WhAM, первые 4','Кодек, все 29 направлений','Кодек, первые 4','Задержки в 4 полосах','Интервалы между пиками')
    for($i=0;$i -lt 6;$i++){
        $y=1020+48*$i
        if($i -eq 0){$g.FillRectangle($blue,63,($y-5),1452,42)}
        Write-PlotText $labels[$i] 77 $y 22 $ink 1
        for($j=0;$j -lt 3;$j++){
            $p='GRF'[$j].ToString()
            $s=$t | Where-Object {$_.panel -eq $p -and $_.arm -eq $a[$i]}
            Write-Cell $s.separable $xs[1+$j] $y 23 $slate 1
            Write-Cell $s.clean $xs[4+$j] $y 23 $low 1
        }
    }
    $g.DrawLine($base,949,953,949,1299)
    Write-PlotText 'Замены дают промежуточные задержки с вероятностью 5 %. В сплошном диапазоне задержка равномерна.' 62 1333 22 $grey
    Write-PlotText 'При перемешанных метках ни один метод не разделил знаки в обеих проверках одной серии.' 62 1387 23 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's98-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
