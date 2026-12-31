$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s134-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1560,1190)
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
try{
    $g.Clear([Drawing.Color]::White)
    $ev=@(Get-DataTable 'events' | Where-Object {$_.method -eq 'H2'})
    $tests=@(Get-DataTable 'tests' | Where-Object {$_.method -eq 'H2'})
    if($ev.Count -ne 2 -or $tests.Count -ne 3 -or ($tests.design -join '') -ne 'IBM'){throw 'Expected two signal panels'}
    Write-PlotText 'ПЕЛЕНГ    /    S134     •     СИНТЕТИЧЕСКИЕ ЗАПИСИ     /     WhAM  H2' 52 27 21 $low 1
    Write-PlotText 'Как часто два окна WhAM ошибались вместе?' 48 68 47 $ink 1
    Write-PlotText 'Один и тот же сигнал измеряли в двух положениях окна со сдвигом 30 мс. Знак задержки известен.' 51 142 25 $grey
    $titles=@('Равномерные задержки','Сбалансированные интервалы')
    $legend=@('Оба ответа верны','Оба ответа ошибочны','Ответы расходятся')
    $colors=@($low,$high,$slate)
    for($j=0;$j -lt 3;$j++){
        $u=58+352*$j
        $g.FillRectangle($colors[$j],$u,219,22,22)
        Write-PlotText $legend[$j] ($u+32) 211 22 $ink
    }
    Write-Cell 'Ошибок среди совпадений' 1331 211 22 $high 1
    for($i=0;$i -lt 2;$i++){
        $row=$ev[$i]
        if([int]$row.unavailable -ne 0){throw 'Missing H2 observations'}
        $y=276+$i*161
        Write-PlotText $titles[$i] 50 $y 25 $ink 1
        Write-PlotText '1 440 событий' 918 $y 23 $grey
        $x=56
        $counts=@([int]$row.CC,[int]$row.WW,[int]$row.conflicts)
        for($j=0;$j -lt 3;$j++){
            $width=[int](1024*$counts[$j]/[int]$row.n)
            $g.FillRectangle($colors[$j],$x,($y+50),($width-2),66)
            Write-Cell $counts[$j] ($x+$width/2) ($y+64) 26 $white 1
            $x+=$width
        }
        $g.FillRectangle($orange,1160,($y+18),340,109)
        Write-Cell (Read-Percent (Get-Fraction $row.wrong_given_agreement)) 1331 ($y+20) 39 $high 1
        Write-Cell ($row.wrong+' из '+$row.agreement) 1331 ($y+80) 22 $ink
    }
    $g.DrawLine($base,53,607,1502,607)
    Write-PlotText 'Насколько чаще совпадают результаты на одном событии?' 50 635 34 $ink 1
    Write-PlotText 'Сравнение с перестановкой целых серий. Доля совпадений означает, что оба ответа верны или оба ошибочны.' 51 695 23 $grey
    Write-PlotText 'Способ сопоставления' 53 767 22 $grey 1
    Write-Cell 'Одно событие' 827 767 22 $grey 1
    Write-Cell 'При перестановке' 1056 767 22 $grey 1
    Write-Cell 'Разница' 1281 767 22 $grey 1
    Write-Cell 'p' 1452 767 22 $grey 1
    $rows=@('Равномерные · по порядку в записи','Сбалансированные · по порядку в записи','Сбалансированные · по знаку и интервалу')
    for($i=0;$i -lt 3;$i++){
        $r=$tests[$i]
        $y=813+64*$i
        if($i -ne 1){$g.FillRectangle($faint,52,$y,1450,63)}
        $delta=(Get-Fraction $r.excess)*50
        Write-PlotText $rows[$i] 63 ($y+13) 23 $ink
        Write-Cell (Read-Percent ((1+(Get-Fraction $r.paired))/2)) 827 ($y+13) 23 $ink
        Write-Cell (Read-Percent ((1+(Get-Fraction $r.center))/2)) 1056 ($y+13) 23 $ink
        $brush=if([int]$r.flagged){$low}else{$grey}
        Write-Cell ('+'+$delta.ToString('0.00',$ru)+' п. п.') 1281 ($y+13) 23 $brush 1
        $label=if((Get-Fraction $r.p) -lt .0001){'<0,0001'}else{((Get-Fraction $r.p).ToString('0.000',$ru))}
        Write-Cell $label 1452 ($y+13) 21 $brush 1
    }
    Write-PlotText 'В последних двух строках использованы одни ответы. Меняется то, какие события сравнивались при перестановке.' 52 1033 22 $grey
    Write-PlotText 'Порог для шести проверок равен 0,00833. В последней строке независимость ошибок остаётся недоказанной.' 52 1074 22 $grey
    Write-PlotText 'По совпадениям двух окон нельзя надёжно определить частоту общих ошибок без дополнительных данных.' 51 1122 24 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's134-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @( $white,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$neutral)+@($fonts.Values)){$v.Dispose()}
}
