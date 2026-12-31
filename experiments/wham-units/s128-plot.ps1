$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s128-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1240)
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
function Format-Tail([double]$v){return $v.ToString('0.00000',$ru)}
try{
    $g.Clear([Drawing.Color]::White)
    $arch=Get-DataTable 'archive'
    $sim=Get-DataTable 'simulation'
    Write-PlotText 'ПЕЛЕНГ    /    S128      •      СИНТЕТИЧЕСКИЕ ПОСЛЕДОВАТЕЛЬНОСТИ' 55 28 20 $low 1
    Write-PlotText 'Какая информация о задержке нужна для различения?' 52 66 47 $ink 1
    Write-PlotText 'При переходе задержки через ноль вероятность следующего положительного знака меняется скачком или плавно.' 56 139 25 $grey
    Write-PlotText '1    Что меняется при замене части ответа WhAM на точное значение' 54 213 32 $ink 1
    Write-PlotText 'Архив S127, 24 серии' 58 273 22 $grey
    Write-Cell 'Победы' 835 273 22 $grey
    Write-Cell 'Потери¹' 1028 273 22 $grey
    Write-Cell 'Значение p' 1221 273 22 $grey
    Write-Cell 'Порог пройден' 1425 273 22 $grey
    $labels=@('Два ответа WhAM','Точный знак + первый ответ WhAM','Диапазон модуля + второй ответ WhAM','Точный знак и диапазон модуля')
    for($i=0;$i -lt 4;$i++){
        $r=$arch[$i]
        $y=312+48*$i
        if($i%2 -eq 0){$g.FillRectangle($faint,56,$y,1465,47)}
        $ok=([int]$r.passed -eq 1)
        $color=if($ok){$low}else{$ink}
        $yn=if($ok){'Да'}else{'Нет'}
        Write-Cell $r.method 89 ($y+7) 24 $color 1
        Write-PlotText $labels[$i] 132 ($y+6) 25 $ink
        Write-Cell ($r.wins+' / 24') 835 ($y+7) 24 $ink
        Write-Cell (([double]$r.logloss).ToString('0.000',$ru)) 1028 ($y+7) 24 $ink
        Write-Cell (Format-Tail $r.p) 1221 ($y+7) 24 $ink
        Write-Cell $yn 1425 ($y+7) 24 $color 1
    }
    Write-PlotText '¹ Средняя логарифмическая потеря на серию. Меньше — лучше. Для успеха нужны p ≤ 0,025 и положительная сумма в каждой половине.' 56 519 20 $grey
    $g.DrawLine($base,58,582,1520,582)
    Write-PlotText '2    Сколько раз сработал тест при известных физических величинах' 54 610 32 $ink 1
    Write-PlotText '1 024 новых эксперимента без WhAM. Законы получают одинаковые модули задержки в каждой паре записей.' 57 664 23 $grey
    $x=574
    $dx=720
    foreach($n in @(0,20,40,60,80,100)){
        $pos=[int]($x+$dx*$n/100)
        $pen=if($n -eq 80){$goal}else{$grid}
        $color=if($n -eq 80){$high}else{$grey}
        $g.DrawLine($pen,$pos,761,$pos,1068)
        Write-Cell ($n.ToString()+' %') $pos 721 20 $color 1
    }
    Write-Cell 'Доля успехов' 1430 719 22 $grey
    $titles=@('Точная задержка','Знак и пять неравных интервалов','То же с оценкой вероятностей','Знак и пять равных интервалов','То же с оценкой вероятностей','Только знак')
    $j=0
    foreach($key in @('E','Q','D','W','F','Z')){
        $r=$sim | Where-Object {$_.method -eq $key}
        $y=787+$j*51
        $color=if([double]$r.low -ge .8){$low}else{$slate}
        $p=[int]($x+$dx*[double]$r.rate)
        $left=[int]($x+$dx*[double]$r.low)
        $right=[int]($x+$dx*[double]$r.high)
        Write-Cell $key 81 ($y-17) 24 $color 1
        Write-PlotText $titles[$j] 120 ($y-17) 24 $ink
        $g.FillRectangle($color,$left,($y-3),($right-$left),6)
        $g.FillEllipse($color,($p-9),($y-9),18,18)
        $g.DrawEllipse($halo,($p-9),($y-9),18,18)
        Write-Cell (Format-Rate $r.rate) 1427 ($y-19) 28 $color 1
        $j++
    }
    Write-PlotText 'Показаны совместные 99%-е интервалы. Для достаточной мощности весь интервал должен лежать от 80 % и выше.' 56 1090 22 $grey
    Write-PlotText 'Контроль с двумя плавными процессами дал 21 срабатывание из 1 024. Без знака различие равно нулю.' 56 1130 22 $grey
    Write-PlotText 'Результат описывает свойства теста. Существование дискретных единиц в записях кашалотов остаётся открытым вопросом.' 56 1182 22 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's128-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
