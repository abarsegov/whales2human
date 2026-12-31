$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s110-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1630)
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





$curve=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#007D83'),5)
$step=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#C74419'),4)
$step.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash
function Get-LengthLabel($number){
    if($null -eq $number -or $number -eq ''){return '—'}
    return ([double]$number).ToString('N0',$ru)
}
try{
    $g.Clear([System.Drawing.Color]::White)
    $all=Get-DataTable 'summary'
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S110                                   СИНТЕТИЧЕСКИЕ ЗАПИСИ    •    31 ДЕКАБРЯ 2026' 62 32 22 $low 1
    Write-PlotText 'Когда скачок и плавный переход неразличимы' 60 86 49 $ink 1
    Write-PlotText 'Если переход целиком помещается между измерениями, обе кривые дают одинаковые значения.' 64 169 25 $grey
    Write-PlotText 'Повторы в тех же точках уменьшают шум, но не позволяют восстановить форму перехода.' 64 209 25 $grey
    Write-PlotText '01    Один и тот же результат в пяти точках' 62 283 33 $ink 1
    Write-PlotText 'Условный пример. Переход шириной 250 мкс помещается между точками −60 и +220 мкс.' 64 338 24 $grey
    $g.FillRectangle($faint,106,410,909,275)
    $g.FillRectangle($green,472,410,420,275)
    foreach($v in @(-300,-200,-100,0,100,200,300)){
        $lx=562+1.5*$v
        $g.DrawLine($base,[float]$lx,410,[float]$lx,685)
        Write-Cell ($v.ToString().Replace('-','−')) $lx 693 21 $grey
    }
    $g.DrawLine($base,110,548,1014,548)
    Write-Cell '+1' 82 430 20 $grey
    Write-Cell '0' 82 535 20 $grey
    Write-Cell '−1' 82 640 20 $grey
    $g.DrawLine($curve,112,653,494.5,653)
    $g.DrawLine($curve,494.5,653,869.5,443)
    $g.DrawLine($curve,869.5,443,1012,443)
    $g.DrawLine($step,112,653,562,653)
    $g.DrawLine($step,562,653,562,443)
    $g.DrawLine($step,562,443,1012,443)
    foreach($point in @(-270,-180,-60,220,280)){
        $xp=562+1.5*$point
        $yp=if($point -lt 0){653}else{443}
        $g.FillEllipse($ink,($xp-8),($yp-8),16,16)
    }
    Write-Cell 'Задержка, мкс' 562 732 22 $grey
    $g.DrawLine($step,1060,433,1122,433)
    Write-PlotText 'Скачок в нуле' 1140 414 24 $ink
    $g.DrawLine($curve,1060,499,1122,499)
    Write-PlotText 'Непрерывный переход' 1140 481 24 $ink
    $g.FillEllipse($ink,1083,557,16,16)
    Write-PlotText 'Измерения' 1140 545 24 $ink
    $g.FillRectangle($green,1062,619,56,28)
    Write-PlotText 'Промежуток без точек' 1140 615 24 $ink
    Write-PlotText '02    Сколько измерений достаточно в расчётной модели' 62 807 32 $ink 1
    Write-PlotText 'Неизвестная граница в пределах ±2500 мкс. Уровни −1 и +1 заданы, стандартное отклонение шума равно 1.' 64 864 23 $grey
    Write-PlotText 'Цель — обнаружить скачок с вероятностью не менее 80 % при риске ложного срабатывания до 5 %.' 64 903 23 $grey
    Write-PlotHeader 976 @('Ширина, мкс','Ошибка, ±мкс','На сетке','С уточнением','Поиск + проверка') @(216,501,782,1050,1333)
    $i=0
    foreach($v in @($all|Where-Object {[double]$_.sigma -eq 1.0})){
        $y=1038+$i*54
        $col=$ink
        if($i -eq 3){$g.FillRectangle($green,63,($y-5),1452,49); $col=$low}
        if($i -eq 5){$g.FillRectangle($orange,63,($y-5),1452,49); $col=$high}
        Write-Cell (Get-LengthLabel (2*[double]$v.width)) 216 $y 24 $col 1
        Write-Cell (([double]$v.delta).ToString('0.###',$ru)) 501 $y 24 $col
        Write-Cell (Get-LengthLabel $v.grid_cost) 782 $y 24 $col
        Write-Cell (Get-LengthLabel $v.active_cost) 1050 $y 24 $col 1
        $desc=if($v.equivalent -eq '1'){'Неразличимы'}else{([int]$v.rounds*[int]$v.scout_r).ToString()+' + '+(2*[int]$v.test_n).ToString()}
        Write-Cell $desc 1333 $y 24 $col
        $i++
    }
    Write-PlotText 'Сетка покрывает весь диапазон ±5000 мкс. При уточнении следующая точка зависит от прошлых измерений.' 65 1392 22 $grey
    Write-PlotText 'Ширина — минимальная длина полного перепада у допустимой непрерывной кривой. Погрешность может' 65 1430 22 $grey
    Write-PlotText 'различаться между точками. Приведены достаточные бюджеты среди проверенных схем.' 65 1466 22 $grey
    $g.FillRectangle($faint,63,1529,1452,71)
    Write-PlotText 'Расчёт относится к калиброванному отклику. Чувствительность самой WhAM здесь не измерялась.' 87 1547 23 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's110-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$curve,$step)+@($fonts.Values)){$v.Dispose()}
}
