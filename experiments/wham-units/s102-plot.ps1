$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s102-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1600)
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





function Format-Metric([double]$v){
    return $v.ToString('F3',$ru).Replace('-','−')
}
function Format-Share([double]$v){
    return (100*$v).ToString('F1',$ru)+' %'
}
function Write-Count([int]$num,[int]$x,[int]$y){
    $br=if($num -ge 18){$low}else{$high}
    Write-Cell ($num.ToString()+'/24') $x $y 25 $br 1
}
try {
    $g.Clear([Drawing.Color]::White)
    $metrics=Get-DataTable 'stability'
    $means=Get-DataTable 'summary'
    $pairs=Get-DataTable 'comparisons'
    $names=@{'H'='WhAM';'D'='Кодек';'U'='Акустика';'T'='Интервал';'L0'='Эталон'}
    Write-PlotText 'ПЕЛЕНГ    /    S102    •    ОПЫТ ОСТАНОВЛЕН    /    ОПИСАТЕЛЬНЫЕ ДАННЫЕ                           31 ДЕКАБРЯ 2026' 62 31 22 $high 1
    Write-PlotText 'Что остаётся после усреднения четырёх положений' 61 80 48 $ink 1
    Write-PlotText 'Аудит выявил ошибку в подписях столбцов шума. Ниже показаны только записи с сигналом.' 63 158 26 $grey
    Write-PlotText 'Две серии по 24 синтетические записи для каждого условия. В каждой записи с сигналом 30 событий.' 63 202 26 $grey
    Write-PlotText '1     Восстановление физической задержки и устойчивость признаков' 63 284 32 $ink 1
    Write-PlotText 'Здесь задержки выбраны независимо. Чем ближе |r| к единице, тем точнее проекция отслеживает задержку.' 63 339 22 $grey
    Write-PlotHeader 395 @('Источник','Серия','Медиана |r|','Знак','|r| ≥ 0,70','Две пары¹','Все позиции¹') @(181,370,555,768,961,1177,1401)
    $i=0
    foreach($a in @('H','D','U','T')){
        foreach($r in @(0,1)){
            $z=@($metrics | Where-Object { $_.arm -eq $a -and [int]$_.fold -eq $r })
            if($z.Length -ne 4){ throw 'Missing arm' }
            $m=$z | Where-Object { $_.panel -eq 'I' }
            $y=455+50*$i
            if($i%2 -eq 0 -and $i -gt 0){$g.DrawLine($grid,66,$y-9,1512,$y-9)}
            Write-Cell $names[$a] 181 $y 25 $ink 1
            Write-Cell ([string]($r+1)) 370 $y 25 $grey
            Write-Cell (Format-Metric $m.rho) 555 $y 25 $ink
            Write-Cell (Format-Share $m.agreement) 768 $y 25 $ink
            Write-Count $m.rho_wins 961 $y
            Write-Count $m.opposite_wins 1177 $y
            Write-Count $m.single_wins 1401 $y
            $i++
        }
    }
    Write-PlotText '¹ Согласие ≥ 0,80 между средними для противоположных фаз или во всех шести сравнениях по отдельности.' 63 867 22 $grey
    Write-PlotText 'Для каждого счётчика требуется 18 успехов. Знак должен совпадать в 80 % событий при общей ориентации.' 63 906 22 $grey
    Write-PlotText '2     Порядок событий при резком и плавном переходах' 63 988 32 $ink 1
    Write-PlotText 'Q — разница между чередованием знаков и чередованием значений. Считаем пары записей, где Q у скачка выше.' 63 1040 22 $grey
    Write-PlotHeader 1094 @('Источник','Серия','Скачок G','Плавный C','Плавный S','G выше C','G выше S') @(181,370,555,768,961,1177,1401)
    $i=0
    foreach($a in @('H','U','L0')){
        foreach($r in @(0,1)){
            $k=$pairs|Where-Object { $_.arm -eq $a -and [int]$_.fold -eq $r }
            $y=1155+49*$i
            if($i%2 -eq 0 -and $i -gt 0){$g.DrawLine($grid,66,$y-9,1512,$y-9)}
            Write-Cell $names[$a] 181 $y 25 $ink 1
            Write-Cell ([string]($r+1)) 370 $y 25 $grey
            $j=0
            foreach($name in @('G','C','S')){
                $v=$means|Where-Object { $_.arm -eq $a -and [int]$_.fold -eq $r -and $_.panel -eq $name }
                Write-Cell (Format-Metric $v.Q) (@(555,768,961)[$j]) $y 25 $ink
                $j++
            }
            Write-Count $k.wins_C 1177 $y
            Write-Count $k.wins_S 1401 $y
            $i++
        }
    }
    $g.FillRectangle($blue,64,1471,1450,89)
    Write-PlotText 'У плавного процесса S те же две теоретические корреляции, что и у скачка G.' 86 1482 24 $ink 1
    Write-PlotText 'Эталон использует истинные задержки. Акустический контроль измеряет центры энергии в четырёх полосах.' 86 1520 22 $ink
    $bmp.Save((Join-Path $PSScriptRoot 's102-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
