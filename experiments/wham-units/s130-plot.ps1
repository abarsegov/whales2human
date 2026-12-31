$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s130-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1290)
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

function Format-P([double]$x){
    if($x -lt .0001){return '< 0,0001'}
    return $x.ToString('0.0000',$ru)
}
$missing=New-PlotBrush '#CCD9E2'
try{
    $g.Clear([Drawing.Color]::White)
    $sum=Get-DataTable 'results'
    $avail=Get-DataTable 'support'
    $main=$sum | Where-Object {$_.method -eq 'H'}
    $labels=@('0–125','125–250','250–1 000','1 000–3 000','3 000–5 000')
    Write-PlotText 'ПЕЛЕНГ    /    S130     •     СИНТЕТИЧЕСКИЕ ЗАПИСИ' 54 26 20 $low 1
    Write-PlotText 'WhAM сохраняет порядок задержек в диапазоне 3–5 мс' 50 64 45 $ink 1
    Write-PlotText 'У двух событий одинаковые знак и диапазон задержки. Проверяем, у какого из них задержка больше по модулю.' 55 130 24 $grey
    Write-PlotText '1    Первая проекция WhAM до и после сдвига записи на 30 мс' 53 194 31 $ink 1
    $g.FillRectangle($low,60,260,22,22)
    Write-PlotText 'Оба раза верно' 91 254 23 $ink
    $g.FillRectangle($missing,363,260,22,22)
    Write-PlotText 'Порядок изменился либо есть ничья' 394 254 23 $ink
    $g.FillRectangle($high,914,260,22,22)
    Write-PlotText 'Оба раза неверно' 945 254 23 $ink
    Write-Cell 'Диапазон, мкс' 159 319 20 $grey 1
    Write-Cell 'Серий' 337 319 20 $grey 1
    Write-Cell 'Пар' 460 319 20 $grey 1
    Write-Cell 'Доли пар по исходу' 855 319 20 $grey 1
    Write-Cell 'Побед' 1256 319 20 $grey 1
    Write-Cell 'Значение p' 1428 319 20 $grey 1
    for($j=0;$j -lt 5;$j++){
        $y=362+65*$j
        $r=$main[$j]
        $s=$avail[$j]
        if($j%2 -eq 0){$g.FillRectangle($faint,55,($y-4),1462,61)}
        Write-Cell $labels[$j] 159 ($y+7) 24 $ink 1
        Write-Cell $s.draws 337 ($y+7) 24 $ink
        Write-Cell $s.pairs 460 ($y+7) 24 $ink
        $xx=540
        if([int]$s.draws -gt 0){
            foreach($kind in @('cc','unresolved','ww')){
                $f=[double]$r.('all_'+$kind)
                $end=$xx+[int](632*$f)
                $brush=if($kind -eq 'cc'){$low}elseif($kind -eq 'ww'){$high}else{$missing}
                $color=if($kind -eq 'unresolved'){$ink}else{[Drawing.Brushes]::White}
                $g.FillRectangle($brush,$xx,($y+3),($end-$xx),44)
                if($end-$xx -gt 83){Write-Cell (Format-Rate $f) (($xx+$end)/2) ($y+10) 21 $color 1}
                $xx=$end
            }
        }
        Write-Cell ($r.wins+' / '+$s.draws) 1256 ($y+7) 24 $ink
        if([int]$s.eligible -eq 0){Write-Cell 'Мало серий' 1428 ($y+8) 21 $grey 1}
        else{
            $paint=if([int]$r.forward_rule){$low}else{$ink}
            Write-Cell (Format-P $r.p) 1428 ($y+7) 23 $paint 1
        }
    }
    Write-PlotText 'Каждая серия имеет один голос. Для проверки нужны минимум 16 серий, в том числе хотя бы шесть в каждой половине.' 55 705 22 $grey
    $g.DrawLine($base,57,762,1518,762)
    Write-PlotText '2    Как часто оба ответа верны в диапазонах с достаточным числом серий' 52 797 31 $ink 1
    $heads=@('Диапазон, мкс','WhAM H1','Модуль H2','Четыре полосы','Кодек','Интервал','Сдвиг на 15¹')
    $xlist=@(160,387,591,819,1049,1230,1420)
    for($j=0;$j -lt 7;$j++){Write-Cell $heads[$j] $xlist[$j] 865 21 $grey 1}
    for($i=2;$i -lt 5;$i++){
        $y=910+57*($i-2)
        if($i%2 -eq 0){$g.FillRectangle($faint,55,($y-2),1462,54)}
        Write-Cell $labels[$i] 160 ($y+7) 23 $ink 1
        $j=1
        foreach($m in @('H','V','U','D','T','R')){
            $item=$sum | Where-Object {$_.method -eq $m -and $_.upper_us -eq $main[$i].upper_us}
            $color=if($m -eq 'H'){$low}else{$ink}
            Write-Cell (Format-Rate $item.all_cc) $xlist[$j] ($y+6) 24 $color ([int]($m -eq 'H'))
            $j++
        }
    }
    Write-PlotText '¹ Значения H1 циклически сдвинуты на 15 событий. «Интервал» использует только время до предыдущего события.' 55 1101 22 $grey
    Write-PlotText 'Доли усреднены сначала по записям внутри серии, затем по сериям. Основная проверка относится только к H1.' 55 1145 22 $grey
    Write-PlotText 'В диапазоне 1–3 мс верный порядок сохранился в 43,3 % пар. Заранее заданный порог составлял 50 %.' 55 1216 23 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's130-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$missing)+@($fonts.Values)){$v.Dispose()}
}
