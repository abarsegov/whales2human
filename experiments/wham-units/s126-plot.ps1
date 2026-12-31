$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s126-'+$name+'.csv'))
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
try{
    $g.Clear([Drawing.Color]::White)
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S126                                  СИНТЕТИЧЕСКИЕ ДАННЫЕ     •     31.12.2026' 57 30 21 $low 1
    Write-PlotText 'Один сигнал, два положения окна, разные знаки' 53 70 48 $ink 1
    Write-PlotText 'Центральный фрагмент сдвинули на 30 мс. Сравнение ниже касается только противоположных ответов.' 58 151 24 $grey
    Write-PlotText '1  /  Как часто выбран верный знак задержки?' 57 221 30 $ink 1
    $choices=Get-DataTable 'choices'
    $events=Get-DataTable 'events'
    Write-PlotText 'Метод' 62 292 22 $grey 1
    Write-Cell 'Конфликты' 456 292 22 $grey 1
    Write-Cell 'Окно 1' 613 292 22 $slate 1
    Write-Cell 'Окно 2' 753 292 22 $slate 1
    Write-Cell 'Сильнейший отклик¹' 1067 292 22 $low 1
    Write-Cell 'Акустика' 1427 292 22 $purple 1
    $i=0
    foreach($r in ($events|Where-Object {$_.split -eq 'both' -and $_.panel -in @('I','GS')})){
        $rows=$choices|Where-Object {$_.readout -eq $r.readout -and $_.panel -eq $r.panel -and $_.split -eq 'both'}
        $y=351+65*$i
        $g.DrawLine($grid,61,($y-12),1518,($y-12))
        $desc=if($r.readout -eq 'F'){'Одна проекция'}else{'Согласие трёх версий'}
        Write-PlotText ($desc+'   ·   '+$r.panel) 62 $y 23 $ink
        Write-Cell $r.conflicts 456 $y 24 $ink 1
        foreach($k in @('A','B','U','H')){
            $row=$rows|Where-Object {$_.choice -eq $k}
            $p=[double]$row.score
            if($k -eq 'H'){
                $g.FillRectangle($blue,862,$y,286,32)
                $g.FillRectangle($low,862,$y,(286*$p),32)
                $g.DrawLine($strong,1005,($y-3),1005,($y+35))
                Write-Cell (Format-Rate $p) 1225 $y 24 $low 1
            }elseif($k -eq 'U'){
                Write-Cell (Format-Rate $p) 1427 $y 24 $purple 1
            }else{
                $x=if($k -eq 'A'){613}else{753}
                Write-Cell (Format-Rate $p) $x $y 23 $slate
            }
        }
        $i++
    }
    Write-PlotText '¹ Полосы от 0 до 100%. Черта соответствует 50%. При равной силе каждому знаку присвоено полбалла.' 58 613 22 $grey
    Write-PlotText 'I — независимые знаки. GS — два процесса со связью соседних знаков, резкий и плавный.' 58 650 22 $grey
    $g.FillRectangle($faint,45,716,1490,375)
    Write-PlotText '2  /  Что происходит при добавлении разрешённых конфликтов?' 65 734 29 $ink 1
    Write-PlotText 'Согласие трёх версий внутри каждого окна. Слева исходное правило, справа добавлен выбор по силе.' 68 787 23 $grey
    Write-PlotText 'Ряды' 78 851 22 $grey 1
    Write-Cell 'Охват всех событий' 517 851 23 $low 1
    Write-Cell 'Точность среди ответов' 1157 851 23 $high 1
    $j=0
    foreach($r in ($events|Where-Object {$_.split -eq 'both' -and $_.readout -eq 'V' -and $_.panel -in @('I','GS')})){
        $y=916+77*$j
        $g.DrawLine($grid,77,($y-15),1493,($y-15))
        Write-PlotText $r.panel 79 $y 26 $ink 1
        Write-Cell ((Format-Rate $r.coverage)+'     →     '+(Format-Rate $r.new_coverage)) 517 $y 28 $low 1
        Write-Cell ((Format-Rate $r.accuracy)+'     →     '+(Format-Rate $r.new_accuracy)) 1157 $y 28 $high 1
        $j++
    }
    Write-PlotText 'Охват вырос, точность снизилась. Ни один вариант не прошёл все проверки по целым сериям.' 56 1146 26 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's126-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
