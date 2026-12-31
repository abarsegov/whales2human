$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s132-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1340)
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

function Read-Percent([double]$rate){return ($rate*100).ToString('0.00',$ru)+' %'}
$neutral=New-PlotBrush '#94A8B7'
try{
    $g.Clear([Drawing.Color]::White)
    $dist=Get-DataTable 'counts' | Where-Object {$_.design -eq 'P' -and $_.method -eq 'H'}
    $exact=Get-DataTable 'exact' | Where-Object {$_.method -eq 'H'}
    $mc=Get-DataTable 'replay' | Where-Object {$_.method -eq 'H'}
    Write-PlotText 'ПЕЛЕНГ   /   S132      •      СИНТЕТИЧЕСКИЕ ЗАПИСИ    /    ДИАПАЗОН 3–5 мс' 55 34 20 $low 1
    Write-PlotText 'Что изменится, если оставить шесть пар на запись?' 52 75 48 $ink 1
    Write-PlotText 'Ответы WhAM и сами записи не менялись. Из 1 447 сравнений в 48 записях случайно оставляли 288.' 55 144 25 $grey
    $g.FillRectangle($faint,55,214,1464,123)
    $cols=@(97,582,1061)
    $big=@('4,16 %','21,13 из 24','87,07 %')
    $small=@('Вероятность 18 побед или меньше','Среднее число побед по сериям','Вероятность 20 побед и больше')
    for($j=0;$j -lt 3;$j++){
        $color=if($j -eq 0){$high}elseif($j -eq 2){$low}else{$ink}
        Write-PlotText $big[$j] $cols[$j] 223 40 $color 1
        Write-PlotText $small[$j] $cols[$j] 284 21 $grey
    }
    Write-PlotText 'Распределение числа побед при случайном отборе пар' 53 379 31 $ink 1
    Write-PlotText 'Точный расчёт для исходных 24 серий. При полном наборе сравнений WhAM выиграла во всех 24.' 56 433 23 $grey
    foreach($t in @(0,10,20,30)){
        $y=779-9*$t
        $g.DrawLine($grid,155,$y,1490,$y)
        Write-Cell ($t.ToString()+' %') 99 ($y-14) 20 $grey
    }
    for($j=0;$j -lt 9;$j++){
        $k=16+$j
        $rate=if($j -eq 0){($dist | Where-Object {[int]$_.k -le 16} | ForEach-Object {[double]$_.probability} | Measure-Object -Sum).Sum}else{[double]$dist[$k].probability}
        $color=if($k -lt 19){$high}elseif($k -eq 19){$neutral}else{$low}
        $x=226+$j*148
        $height=[int](900*$rate)
        $g.FillRectangle($color,($x-45),(779-$height),90,$height)
        Write-Cell (Read-Percent $rate) $x (741-$height) 20 $ink 1
        $label=if($j -eq 0){'≤ 16'}else{$k.ToString()}
        Write-Cell $label $x 794 22 $ink 1
    }
    Write-Cell '18 или меньше — результат сбалансированной выборки или ниже' 421 845 21 $high 1
    Write-Cell '20 и больше — пройден порог по числу серий' 1177 845 21 $low 1
    $g.DrawLine($base,56,903,1520,903)
    Write-PlotText 'Влияние отбора записей и способа составления пар' 54 933 30 $ink 1
    Write-PlotText 'Отбор' 62 997 21 $grey 1
    Write-Cell 'Записей' 826 997 21 $grey 1
    Write-Cell 'Пар' 979 997 21 $grey 1
    Write-Cell '≤ 18 побед¹' 1172 997 21 $grey 1
    Write-Cell 'Все условия²' 1400 997 21 $grey 1
    $labels=@('Шесть случайных пар на запись','Те же пары в записях с тройками обоих знаков','Все пары внутри тройки каждого знака')
    for($j=0;$j -lt 3;$j++){
        $id=@('P','CP','CT')[$j]
        $res=$exact | Where-Object {$_.design -eq $id}
        $run=$mc | Where-Object {$_.design -eq $id}
        $y=1041+54*$j
        if($j%2 -eq 0){$g.FillRectangle($faint,56,($y-5),1464,50)}
        Write-PlotText $labels[$j] 62 $y 23 $ink
        Write-Cell (@('48','41','41')[$j]) 826 $y 23 $ink
        Write-Cell (@('288','246','246')[$j]) 979 $y 23 $ink
        Write-Cell (Read-Percent $res.low) 1172 $y 23 $ink 1
        Write-Cell (Read-Percent $run.rate) 1400 $y 23 $low 1
    }
    Write-PlotText '¹ Точная вероятность на зафиксированных записях. ² Доля успехов при 16 384 повторных отборах для каждого варианта.' 55 1220 22 $grey
    Write-PlotText 'Состав записей влияет на результат. Этот опыт не устанавливает причину различий между исходными выборками.' 55 1275 23 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's132-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$neutral)+@($fonts.Values)){$v.Dispose()}
}
