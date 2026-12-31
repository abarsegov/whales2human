$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s103-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1440)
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





function Format-Value([double]$v){ return $v.ToString('F3',$ru) }
function Write-Marker([int]$x,[int]$y,$color){
    $g.FillEllipse($color,$x-11,$y-11,22,22)
    $g.DrawEllipse($halo,$x-11,$y-11,22,22)
}
try {
    $g.Clear([Drawing.Color]::White)
    $rows=Get-DataTable 'summary'
    $pairs=Get-DataTable 'contrasts'
    $small=Get-DataTable 'resolution'
    $sub=@($rows|Where-Object { $_.arm -eq 'HR' -and $_.panel -eq 'I' })
    if($sub.Length -ne 4){ throw 'Incomplete results' }
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S103                                  СИНТЕТИЧЕСКИЕ ЗАПИСИ     •     31 ДЕКАБРЯ 2026' 62 31 22 $low 1
    Write-PlotText 'Поправка уменьшила влияние сдвига' 60 83 53 $ink 1
    Write-PlotText 'Ни одна запись с независимыми задержками не достигла порога устойчивости 0,80.' 64 167 26 $grey
    Write-PlotText 'В S102 использованы четыре положения сигнала. В S99 проверены два положения со сдвигом на 30 мс.' 64 207 26 $grey
    Write-PlotText '1     Самое слабое согласие между положениями' 64 285 34 $ink 1
    Write-Marker 83 365 $slate
    Write-PlotText 'До поправки' 105 346 25 $slate 1
    Write-Marker 353 365 $low
    Write-PlotText 'После поправки' 374 346 25 $low 1
    Write-PlotText 'Медианы по 24 записям каждой серии' 737 346 25 $grey
    $x0=372
    $span=760
    Write-PlotHeader 413 @('Архив','Серия','0','0,20','0,40','0,60','0,80','1','Улучшение','≥ 0,80') @(130,252,372,524,676,828,980,1132,1280,1440)
    for($i=0;$i -lt 6;$i++){
        $x=$x0+152*$i
        $pen=if($i -eq 4){$goal}else{$grid}
        $g.DrawLine($pen,$x,460,$x,807)
    }
    for($i=0;$i -lt 4;$i++){
        $v=$sub[$i]
        $old=$rows|Where-Object { $_.arm -eq 'H' -and $_.panel -eq 'I' -and $_.bank -eq $v.bank -and $_.fold -eq $v.fold }
        $win=$pairs|Where-Object { $_.contrast -eq 'HR-H' -and $_.bank -eq $v.bank -and $_.fold -eq $v.fold }
        $y=502+86*$i
        Write-Cell ('S'+$v.bank) 130 ($y-19) 26 $ink 1
        Write-Cell ([string](1+[int]$v.fold)) 252 ($y-19) 26 $grey
        $a=[int]($x0+$span*[double]$old.single)
        $b=[int]($x0+$span*[double]$v.single)
        $g.DrawLine($strong,$a,$y,$b,$y)
        Write-Marker $a $y $slate
        Write-Marker $b $y $low
        Write-Cell (Format-Value $old.single) ($a-61) ($y-18) 24 $slate 1
        Write-Cell (Format-Value $v.single) ($b+62) ($y-18) 24 $low 1
        Write-Cell ($win.wins+'/24') 1280 ($y-19) 25 $low 1
        Write-Cell ($v.single_n+'/24') 1440 ($y-19) 25 $high 1
    }
    Write-PlotText 'Для каждой записи взято минимальное согласие из всех пар положений. Справа указано число записей.' 65 830 23 $grey
    Write-PlotText '2     Насколько точно восстановлена задержка после поправки' 64 920 33 $ink 1
    Write-PlotHeader 998 @('Архив','Серия','|r| для среднего','Худшее |r|','|r| ≥ 0,70¹','Знак','Вблизи нуля²') @(130,252,476,731,943,1120,1361)
    for($i=0;$i -lt 4;$i++){
        $v=$sub[$i]
        $nz=$small|Where-Object { $_.arm -eq 'HR' -and $_.bank -eq $v.bank -and $_.fold -eq $v.fold }
        $y=1056+51*$i
        Write-Cell ('S'+$v.bank) 130 $y 25 $ink 1
        Write-Cell ([string](1+[int]$v.fold)) 252 $y 25 $grey
        Write-Cell (Format-Value $v.pooled) 476 $y 25 $ink
        Write-Cell (Format-Value $v.rho) 731 $y 25 $ink
        Write-Cell ($v.rho_n+'/24') 943 $y 25 $high 1
        Write-Cell ((100*[double]$v.agreement).ToString('F1',$ru)+' %') 1120 $y 25 $ink
        Write-Cell ($nz.hit+' из '+$nz.actual) 1361 $y 25 $high 1
    }
    $g.FillRectangle($faint,64,1280,1450,119)
    Write-PlotText '¹ Медианы абсолютных корреляций и число записей, где каждое положение преодолело порог 0,70.' 81 1295 23 $ink
    Write-PlotText '² Сколько задержек в пределах ±125 мкс распознано в исходном положении по всем четырём условиям.' 81 1342 23 $ink
    $bmp.Save((Join-Path $PSScriptRoot 's103-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
