$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s136-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1370)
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
    $table=@(Get-DataTable 'results')
    if($table.Count -ne 12){throw 'Missing methods'}
    Write-PlotText 'ПЕЛЕНГ    /    S136     •     СИНТЕТИЧЕСКИЕ СИГНАЛЫ     /     12 ОТЛОЖЕННЫХ СЕРИЙ' 53 30 21 $low 1
    Write-PlotText 'Что помогает узнать событие в другой записи?' 48 73 48 $ink 1
    Write-PlotText 'Среди 30 кандидатов ищем импульс на том же месте в последовательности. Сравниваем, какую долю из 29' 52 152 25 $grey
    Write-PlotText 'других кандидатов он опережает, если задержки повторяются и если они заменены другой последовательностью.' 52 190 25 $grey
    Write-PlotText 'Прибавка за совпадение последовательностей, процентные пункты' 49 271 32 $ink 1
    $labels=@('WhAM · обученное сравнение','WhAM · прямое сравнение','Кодек','Четыре частотные полосы','WhAM · случайные пары','Только время пика')
    $codes=@('H','C','D','U','R','T')
    $names=@('Равномерные задержки','Сбалансированные интервалы')
    $shades=@($low,$slate,$slate,$high,$neutral,$neutral)
    for($j=0;$j -lt 2;$j++){
        $x=523+522*$j
        Write-Cell $names[$j] ($x+200) 350 23 $ink 1
        for($k=0;$k -le 3;$k++){
            $off=$x+120*$k
            $g.DrawLine($grid,$off,437,$off,846)
            Write-Cell ([string](10*$k)) $off 398 19 $grey
        }
        for($i=0;$i -lt 6;$i++){
            $y=448+67*$i
            $r=$table | Where-Object {$_.method -eq $codes[$i] -and $_.panel -eq 'IB'[$j].ToString()}
            if($j -eq 0){
                Write-PlotText $labels[$i] 52 ($y+2) 24 $ink ([int]($i -eq 0))
            }
            $v=100*(Get-Fraction $r.delta)
            if($v -lt 0 -or $v -gt 30){throw 'Rescale axes'}
            $width=[int]($v*12)
            $g.FillRectangle($shades[$i],$x,$y,[Math]::Max(1,$width),40)
            Write-PlotText ($v.ToString('0.00',$ru)) ($x+$width+9) ($y+1) 23 $ink 1
        }
    }
    $g.DrawLine($base,53,876,1518,876)
    Write-PlotText 'Как часто нужная позиция оказывалась на первом месте?' 50 912 31 $ink 1
    Write-PlotText 'По времени легко угадать номер импульса даже в записи с другими задержками.' 52 966 23 $grey
    Write-PlotText 'Равномерные задержки' 58 1030 22 $grey 1
    Write-Cell 'Та же последовательность' 769 1030 22 $grey 1
    Write-Cell 'Другая последовательность' 1258 1030 22 $grey 1
    for($t=0;$t -lt 2;$t++){
        $code=@('H','T')[$t]
        $r=$table | Where-Object {$_.method -eq $code -and $_.panel -eq 'I'}
        $y=1073+69*$t
        $g.FillRectangle($faint,54,$y,1460,65)
        Write-PlotText (@('WhAM · обученное сравнение','Только время пика')[$t]) 65 ($y+12) 24 $ink
        Write-Cell (Read-Percent (Get-Fraction $r.top)) 769 ($y+10) 27 $ink 1
        Write-Cell (Read-Percent (Get-Fraction $r.other_top)) 1258 ($y+10) 27 $ink 1
    }
    Write-PlotText 'WhAM заморожена. Способ сравнения обучен по порядку пиков. При проверке векторы перемешаны.' 52 1250 22 $grey
    Write-PlotText 'Найдено соответствие между записями. Существование дискретных единиц этим опытом не установлено.' 52 1290 24 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's136-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @( $white,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$neutral)+@($fonts.Values)){$v.Dispose()}
}
