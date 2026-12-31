$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s127-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1260)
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
    $tests=Get-DataTable 'tests'
    $points=Get-DataTable 'draws'
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S127                                  СИНТЕТИЧЕСКИЕ ДАННЫЕ     •     31.12.2026' 57 29 21 $low 1
    Write-PlotText 'WhAM различает зависимость, но её вид остаётся неясным' 54 75 42 $ink 1
    Write-PlotText 'Две проекции замороженной модели. На этапе проверки алгоритм не получает истинные задержки.' 57 146 24 $grey
    Write-PlotText '1  /  Какой процесс сравниваем с резкой сменой знака?' 56 213 29 $ink 1
    Write-PlotText 'Данные для сравнения' 59 277 22 $grey 1
    Write-Cell 'Победы по сериям' 789 277 22 $grey 1
    Write-Cell 'p' 1168 277 22 $grey 1
    Write-Cell 'Результат' 1401 277 22 $grey 1
    $i=0
    foreach($k in @('GI0','GI1','GS')){
        $r=$tests|Where-Object {$_.method -eq 'J' -and $_.test -eq $k}
        $label=@('Случайные знаки  ·  серии 13–24','Случайные знаки  ·  серии 1–12','Плавный переход  ·  все серии')[$i]
        $y=331+65*$i
        $g.DrawLine($grid,59,($y-13),1518,($y-13))
        $br=if($r.passed -eq '1'){$low}else{$high}
        $msg=if($r.passed -eq '1'){'Пройдено'}else{'Не пройдено'}
        Write-PlotText $label 61 $y 24 $ink
        $g.FillRectangle($blue,573,$y,314,32)
        $g.FillRectangle($br,573,$y,(314.0*[double]$r.wins/[int]$r.n),32)
        Write-Cell ($r.wins+' / '+$r.n) 973 $y 24 $br 1
        Write-Cell (Format-Tail $r.p) 1168 $y 23 $ink 1
        Write-Cell $msg 1401 $y 24 $br 1
        $i++
    }
    Write-PlotText 'Перестановочный тест учитывает величину разницы в каждой серии. Порог p равен 0,025.' 58 527 22 $grey
    $g.FillRectangle($faint,44,611,1490,514)
    Write-PlotText '2  /  Резкий или плавный переход   ·   результаты 24 серий' 68 629 29 $ink 1
    $g.FillRectangle($low,73,701,20,20)
    Write-PlotText 'Верный порядок' 103 694 21 $ink
    $g.FillRectangle($high,346,701,20,20)
    Write-PlotText 'Обратный порядок' 377 694 21 $ink
    $g.FillRectangle($slate,664,701,20,20)
    Write-PlotText 'Ничья' 695 694 21 $ink
    Write-Cell 'Победы' 1240 694 21 $grey 1
    Write-Cell 'p' 1426 694 21 $grey 1
    $names=@{J='Две проекции WhAM';P='Только знак WhAM';L='Только первая проекция';T='Интервал до импульса';U='Акустика по четырём полосам';R='Перемешанный порядок';Q='Истинный знак и диапазон';E='Точная задержка'}
    $i=0
    foreach($a in @('J','P','L','T','U','R','Q','E')){
        $r=$tests | Where-Object {$_.method -eq $a -and $_.test -eq 'GS'}
        $v=@($points|Where-Object {$_.method -eq $a})
        $y=753+43*$i
        $tone=if($a -in @('Q','E')){$purple}else{$ink}
        Write-PlotText $names[$a] 69 $y 22 $tone 1
        for($j=0;$j -lt 24;$j++){
            $col=if([double]$v[$j].gs -gt 0){$low}elseif([double]$v[$j].gs -lt 0){$high}else{$slate}
            $x=495+27*$j+12*[int]($j -ge 12)
            $g.FillRectangle($col,$x,($y+3),22,23)
        }
        Write-Cell ($r.wins+' / 24') 1240 $y 22 $tone 1
        Write-Cell (Format-Tail $r.p) 1426 $y 22 $tone 1
        $i++
    }
    Write-PlotText 'Последние две строки используют известные параметры генератора. Только они прошли трудное сравнение.' 56 1150 23 $ink 1
    Write-PlotText 'Одна серия содержит две записи каждого процесса. Цвет кодирует направление, а не величину разницы.' 58 1195 21 $grey
    $bmp.Save((Join-Path $PSScriptRoot 's127-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
