$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s106-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1500)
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





function Write-Rate([string]$v,[int]$x,[int]$y,$brush) {
    Write-Cell ((100*[double]$v).ToString('F1',$ru)+' %') $x $y 24 $brush 1
}
function Get-SummaryItem([string]$arm,[string]$shift,[string]$law){
    $result=@($rows|Where-Object { $_.arm -eq $arm -and $_.k -eq $shift -and $_.panel -eq $law })
    if($result.Length -ne 1){throw 'Row missing'}
    return $result[0]
}
try{
    $g.Clear([System.Drawing.Color]::White)
    $rows=@(Get-DataTable 'summary'|Where-Object {$_.fold -eq 'all'})
    $stable=@(Get-DataTable 'stability'|Where-Object {$_.fold -eq 'all'})
    $bounds=@(Get-DataTable 'bound'|Where-Object {$_.fold -eq 'all' -and $_.arm -eq 'H'})
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S106                                 СИНТЕТИЧЕСКИЕ ЗАПИСИ     •     31 ДЕКАБРЯ 2026' 62 31 22 $low 1
    Write-PlotText 'WhAM передаёт задержки в миллисекундах' 60 84 51 $ink 1
    Write-PlotText 'После обучения на известных задержках признак слоя 10 передаёт общий ход сигнала.' 64 167 26 $grey
    Write-PlotText 'Для задержек в пределах ±125 мкс точности этого линейного прогноза не хватило.' 64 206 26 $grey
    Write-PlotText '01    Во всём диапазоне от −5 до +5 мс' 62 275 33 $ink 1
    Write-PlotText 'Независимые задержки, 1 440 событий. Каждую запись проверяли в двух положениях.' 64 330 24 $grey
    Write-PlotHeader 386 @('Источник','Сдвиг записи','Корреляция с задержкой','Верный знак','Ошибка¹') @(220,486,855,1224,1420)
    $names=@('Слой 10 WhAM','Кодек','Четыре полосы')
    $arms=@('H','D','U')
    for($i=0;$i -lt 6;$i++){
        $j=[int][math]::Floor($i/2)
        $k=if($i%2 -eq 0){'0'}else{'3'}
        $v=Get-SummaryItem $arms[$j] $k 'I'
        $col=if($j -eq 2){$low}elseif($j -eq 0){$ink}else{$slate}
        $y=446+51*$i
        Write-PlotText $names[$j] 81 $y 24 $col 1
        Write-Cell ($([int]$k*10).ToString()+' мс') 486 $y 24 $grey
        $g.FillRectangle($faint,644,($y+4),314,23)
        $g.FillRectangle($col,644,($y+4),[int](314*[double]$v.pearson),23)
        Write-Cell ([double]$v.pearson).ToString('F3',$ru) 1028 $y 24 $col 1
        Write-Rate $v.sign 1224 $y $col
        Write-Cell (([double]$v.mae).ToString('N0',$ru)+' мкс') 1420 $y 24 $col
    }
    Write-PlotText '¹ Средняя абсолютная ошибка. Значения корреляции округлены до тысячных.' 68 770 21 $grey
    Write-PlotText '02    Сколько малых задержек найдено с верным знаком' 62 842 33 $ink 1
    Write-PlotText 'Все четыре закона задержек, 149 малых задержек среди 5 760. Указано число верных ответов из 149.' 64 898 24 $grey
    Write-PlotHeader 955 @('Источник','Исходная запись','Сдвиг на 30 мс','В обоих положениях') @(240,628,933,1308)
    for($j=0;$j -lt 3;$j++){
        $v=Get-SummaryItem $arms[$j] '0' 'all'
        $u=Get-SummaryItem $arms[$j] '3' 'all'
        $w=$stable|Where-Object {$_.arm -eq $arms[$j]}
        if($w.central -ne '149'){throw 'Unexpected count'}
        $col=if($j -eq 2){$low}elseif($j -eq 0){$high}else{$slate}
        $y=1018+63*$j
        Write-PlotText $names[$j] 81 $y 26 $col 1
        Write-Cell $v.signed_hit 628 $y 28 $col 1
        Write-Cell $u.signed_hit 933 $y 28 $col 1
        $g.FillRectangle($faint,1145,($y+6),230,24)
        if([int]$w.both -gt 0){$g.FillRectangle($col,1145,($y+6),[int](230*[int]$w.both/149),24)}
        Write-Cell $w.both 1445 $y 28 $col 1
    }
    $g.FillRectangle($faint,64,1232,1450,202)
    Write-PlotText 'Поможет ли поправка шкалы?' 86 1250 27 $ink 1
    Write-PlotText ('После любой монотонной поправки шкалы число верно определённых знаков среди малых задержек') 86 1300 24 $ink
    Write-PlotText ('не превысит '+$bounds[0].max_correct+' и '+$bounds[1].max_correct+' из 149 в двух положениях записи. Для 80 % нужно хотя бы 120 верных знаков.') 86 1338 24 $ink
    Write-PlotText 'Граница рассчитана для одной линейной проекции слоя 10. На всё представление WhAM она не распространяется.' 86 1387 20 $grey
    $bmp.Save((Join-Path $PSScriptRoot 's106-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
