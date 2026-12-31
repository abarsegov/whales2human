$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s131-'+$name+'.csv'))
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
function Format-Rate([double]$x){return ($x*100).ToString('0.0',$ru)+' %'}
function Format-Tail([double]$v){return $v.ToString('0.00000',$ru)}


$bar=New-PlotBrush '#D9EBED'
$muted=New-PlotBrush '#BFCED7'
$accent=[Drawing.Pen]::new($purple,4)
$dash=[Drawing.Pen]::new($high,2)
$dash.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash
function Get-RateX([double]$v){return [int](340+650*$v)}
function Write-Panel([string]$letter,[int]$start,[string]$title,[string]$sub){
    Write-PlotText $title 54 $start 32 $ink 1
    Write-PlotText $sub 55 ($start+49) 22 $grey
    $ranges=@('0–125','125–250','250–1 000','1 000–3 000','3 000–5 000')
    $s=$start+102
    Write-Cell 'Задержка, мкс' 140 $s 20 $grey 1
    Write-Cell 'Пар' 276 $s 20 $grey 1
    foreach($n in @(0,25,50,75,100)){
        $pos=Get-RateX ($n/100)
        $color=if($n -eq 50){$high}else{$grey}
        Write-Cell ($n.ToString()+' %') $pos $s 18 $color 1
    }
    Write-Cell 'WhAM' 1074 $s 20 $grey 1
    Write-Cell 'Акустика' 1215 $s 20 $grey 1
    Write-Cell 'Итог для WhAM' 1406 $s 20 $grey 1
    for($j=0;$j -lt 5;$j++){
        $y=$s+58+$j*58
        if($j%2 -eq 0){$g.FillRectangle($faint,55,($y-27),1465,54)}
        $s0=($avail | Where-Object {$_.panel -eq $letter})[$j]
        $h=($sum | Where-Object {$_.panel -eq $letter -and $_.method -eq 'H'})[$j]
        $u=($sum | Where-Object {$_.panel -eq $letter -and $_.method -eq 'U'})[$j]
        $graded=($gates.panels.$letter)[$j].primary
        $style=if($graded -eq 'passed'){$low}elseif($graded -eq 'unsupported'){$grey}else{$ink}
        $state=switch($graded){
            'passed' {'Пройдено'}
            'failed' {'Не пройдено'}
            'control_stop' {'Стоп по контролю'}
            default {'Мало серий'}
        }
        Write-Cell $ranges[$j] 141 ($y-16) 22 $ink 1
        Write-Cell $s0.pairs 276 ($y-16) 22 $grey
        Write-Cell $state 1406 ($y-16) 21 $style 1
        if($graded -eq 'unsupported'){
            Write-Cell ('Серий с парами — '+$s0.draws+' / 24') 665 ($y-16) 21 $grey
            Write-Cell '—' 1074 ($y-16) 22 $grey
            Write-Cell '—' 1215 ($y-16) 22 $grey
        }else{
            $hx=Get-RateX $h.all_cc
            $ux=Get-RateX $u.all_cc
            $g.DrawLine($base,340,$y,990,$y)
            $g.FillRectangle($low,340,($y-6),($hx-340),12)
            $g.FillEllipse($low,($hx-9),($y-9),18,18)
            $g.DrawLine($accent,$ux,($y-15),$ux,($y+15))
            Write-Cell (Format-Rate $h.all_cc) 1074 ($y-16) 22 $low 1
            Write-Cell (Format-Rate $u.all_cc) 1215 ($y-16) 22 $purple 1
        }
    }
    for($i=0;$i -lt 5;$i++){
        if(($gates.panels.$letter)[$i].primary -ne 'unsupported'){
            $yy=$s+58+58*$i
            $g.DrawLine($dash,665,($yy-27),665,($yy+27))
        }
    }
}
try{
    $sum=Get-DataTable 'results'
    $avail=Get-DataTable 'support'
    $gates=Get-Content -LiteralPath (Join-Path $PSScriptRoot 's131-gates.json') -Raw | ConvertFrom-Json
    $g.Clear([Drawing.Color]::White)
    Write-PlotText 'ПЕЛЕНГ    /    S131     •     НОВЫЕ СИНТЕТИЧЕСКИЕ ЗАПИСИ' 55 29 20 $low 1
    Write-PlotText 'Какие задержки WhAM различает при сдвиге записи?' 51 65 44 $ink 1
    Write-PlotText 'У пары событий совпадают знак и диапазон. Считаем долю пар, верно упорядоченных и до, и после сдвига записи на 30 мс.' 55 132 23 $grey
    $g.FillRectangle($low,61,198,49,12)
    $g.FillEllipse($low,100,195,18,18)
    Write-PlotText 'Первая проекция WhAM' 132 186 22 $low 1
    $g.DrawLine($accent,512,188,512,218)
    Write-PlotText 'Четыре акустические полосы' 530 186 22 $purple 1
    $g.DrawLine($dash,959,188,959,218)
    Write-PlotText 'Порог для двух верных ответов' 975 186 22 $high 1
    Write-Panel 'B' 255 '1    Одинаковое число пар в каждом диапазоне' 'По три события на каждое сочетание знака и диапазона. Для всех пяти сравнений есть данные из 24 серий.'
    $g.DrawLine($base,55,712,1520,712)
    Write-Panel 'I' 741 '2    Повторение исходного опыта на новых записях' 'Задержки равномерны от −5 до 5 мс. В узких диапазонах результат показываем только при достаточном числе серий.'
    $g.DrawLine($base,55,1201,1520,1201)
    Write-PlotText 'Для зачёта нужны также не менее 60 % верных сравнений в каждой позиции, проверка обеих половин и p ≤ 0,005.' 55 1237 22 $grey
    Write-PlotText 'Сначала усредняем пары в записи, затем записи в серии и только затем серии. Время событий находят детекторы.' 55 1282 22 $grey
    Write-PlotText 'Диапазон 3–5 мс прошёл проверку при равномерных задержках. При равном числе пар порог не пройден.' 55 1353 25 $ink 1
    Write-PlotText 'Результат относится к заданному акустическому параметру. Вопрос о естественных дискретных единицах остаётся открытым.' 55 1400 22 $grey
    $bmp.Save((Join-Path $PSScriptRoot 's131-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$bar,$muted,$accent,$dash)+@($fonts.Values)){$v.Dispose()}
}
