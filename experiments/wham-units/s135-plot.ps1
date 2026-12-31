$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s135-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1570,1330)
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
function Get-Fraction([string]$value){
    $pair=$value.Split('/')
    if($pair.Length -eq 1){return [double]$pair[0]}
    return [double]$pair[0]/[double]$pair[1]
}
$white=New-PlotBrush '#FFFFFF'
function Format-Difference([double]$delta){return (100*$delta).ToString('+0.00;-0.00;0.00',$ru)+' п. п.'}
try{
    $g.Clear([Drawing.Color]::White)
    $main=@(Get-DataTable 'primary' | Where-Object {$_.method -eq 'H2'})
    $pairs=@(Get-DataTable 'pairs' | Where-Object {$_.method -eq 'H2'})
    $draws=@(Get-DataTable 'draws' | Where-Object {$_.method -eq 'H2'})
    $ref=@(Get-DataTable 'reference' | Where-Object {$_.method -eq 'H2'})
    if($main.Count -ne 2 -or $draws.Count -ne 48 -or ($main.panel -join '') -ne 'IB' -or $ref.Count -ne 3){throw 'Incomplete S135 data'}
    Write-PlotText 'ПЕЛЕНГ   /   S135      •      СИНТЕТИЧЕСКИЕ СИГНАЛЫ      /      WhAM  H2' 52 28 21 $low 1
    Write-PlotText 'Как смена записи влияет на общие ошибки?' 48 70 47 $ink 1
    Write-PlotText 'Задержки в каждом событии прежние. В новом сигнале изменены моменты импульсов, фазы, уровни и фон.' 52 143 24 $grey
    Write-PlotText 'Доля сравнений, где оба окна ошиблись со знаком задержки' 50 223 31 $ink 1
    Write-PlotText 'В обоих случаях сравнивали окна со сдвигом 30 мс. В каждом наборе по 1 440 событий и два сравнения на событие.' 51 276 23 $grey
    Write-PlotText 'Задержки' 58 346 22 $grey 1
    Write-Cell 'Одна запись' 617 346 22 $grey 1
    Write-Cell 'Разные записи' 887 346 22 $grey 1
    Write-Cell 'Разница' 1152 346 22 $grey 1
    Write-Cell 'Выше 1 п. п.' 1390 346 22 $grey 1
    $labels=@('Равномерные','Сбалансированные')
    for($i=0;$i -lt 2;$i++){
        $h=$main[$i]
        $y=390+$i*80
        $g.FillRectangle($faint,54,$y,1452,75)
        $a=$pairs | Where-Object {$_.panel -eq $h.panel -and $_.pair -eq 'within'}
        $b=$pairs | Where-Object {$_.panel -eq $h.panel -and $_.pair -eq 'across'}
        Write-PlotText $labels[$i] 62 ($y+18) 25 $ink 1
        Write-Cell (Read-Percent (Get-Fraction $a.rate)) 617 ($y+14) 30 $ink 1
        Write-Cell (Read-Percent (Get-Fraction $b.rate)) 887 ($y+14) 30 $ink 1
        Write-Cell (Format-Difference (Get-Fraction $h.delta)) 1152 ($y+18) 24 $low 1
        Write-Cell ($h.wins+' из 24 серий') 1390 ($y+21) 22 $ink 1
    }
    Write-PlotText 'Разница по сериям, в процентных пунктах' 51 598 30 $ink 1
    Write-PlotText 'При положительной разнице два окна одной записи ошибались вместе чаще. Пунктир показывает порог +1 п. п.' 52 654 22 $grey
    $size=[Math]::Max(5.0,[Math]::Ceiling((($draws|ForEach-Object {[Math]::Abs([double]$_.net/1.2)})|Measure-Object -Maximum).Maximum/5)*5)
    for($i=0;$i -lt 2;$i++){
        $left=122+734*$i
        $top=786
        $scale=132/$size
        $cy=$top+132
        Write-Cell $labels[$i] ($left+309) 716 25 $ink 1
        foreach($v in @($size,0,(-$size))){
            $yy=$cy-$v*$scale
            $g.DrawLine($base,$left,[int]$yy,($left+624),[int]$yy)
            Write-Cell ($v.ToString('0',$ru)) ($left-38) ($yy-15) 20 $grey
        }
        $data=@($draws|Where-Object {$_.panel -eq $main[$i].panel})
        for($j=0;$j -lt 24;$j++){
            $v=[double]$data[$j].net/1.2
            if([int]$data[$j].draw -ne $j){throw 'Wrong order'}
            $x=$left+13+26*$j
            $y=[int]($cy-$scale*$v)
            $brush=if($v -gt 1){$low}elseif($v -lt 0){$high}else{$neutral}
            $g.FillRectangle($brush,($x-8),[Math]::Min($cy,$y),16,[Math]::Max(2,[Math]::Abs($cy-$y)))
            if($j -in @(0,5,11,17,23)){Write-Cell ([string]($j+1)) $x 1062 19 $grey}
        }
        $g.DrawLine($weak,($left+312),$top,($left+312),($cy+132))
        $g.DrawLine($goal,$left,[int]($cy-$scale),($left+624),[int]($cy-$scale))
    }
    Write-Cell 'Номер серии' 800 1096 20 $grey
    $g.DrawLine($base,55,1154,1510,1154)
    Write-PlotText 'Порог по числу серий проверяли отдельно для каждого набора. Для вывода также нужны положительная разница' 52 1178 22 $grey
    Write-PlotText 'в каждой половине и средняя разница свыше 1 п. п. Исходный набор записей уже изучался ранее.' 52 1212 22 $grey
    Write-PlotText 'Общие ошибки характеризуют устойчивость измерения. Обнаружение дискретных единиц требует отдельной проверки.' 52 1264 23 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's135-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @( $white,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$neutral)+@($fonts.Values)){$v.Dispose()}
}
