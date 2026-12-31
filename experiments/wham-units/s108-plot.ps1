$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s108-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1565)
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





function Format-Score([string]$n){return ([double]$n).ToString('F3',$ru).Replace('-','−')}
function Get-Value($data,[string]$b,[string]$w,[string]$a){
    $v=@($data|Where-Object { $_.bank -eq $b -and $_.support -eq $w -and $_.arm -eq $a })
    if($v.Length -ne 1){throw 'Expected one row'}
    return $v[0]
}
try{
    $g.Clear([System.Drawing.Color]::White)
    $all=Get-DataTable 'summary'
    $sig=Get-DataTable 'signs'
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S108                                  СИНТЕТИЧЕСКИЕ ЗАПИСИ    •    31 ДЕКАБРЯ 2026' 62 31 22 $low 1
    Write-PlotText 'Что осталось за пределами двух средних WhAM' 60 83 49 $ink 1
    Write-PlotText 'Остаток сохранил около 43 % суммы квадратов признаков. Сходство событий в нём не повторилось' 64 165 25 $grey
    Write-PlotText 'на независимых записях, когда события сопоставили по величине и знаку задержки.' 64 203 25 $grey
    Write-PlotText '01    Сдвиг одной записи и перенос на другую' 62 274 33 $ink 1
    Write-PlotText 'По 24 пары записей на архив. Каждая ячейка показывает медиану самого слабого совпадения в паре.' 64 330 24 $grey
    $arms=@('F','P','Q','D','T','U')
    $names=@('WhAM, все кадры окна','WhAM, два средних','WhAM, остаток','Кодек, все кадры окна','Интервал между пиками','Четыре полосы')
    Write-PlotHeader 384 @('Источник','Сдвиг S102','Сдвиг S99','Перенос S102','Перенос S99','Успехи¹') @(245,567,760,971,1195,1410)
    for($i=0;$i -lt 6;$i++){
        $x=Get-Value $all '102' 'all' $arms[$i]
        $z=Get-Value $all '99' 'all' $arms[$i]
        if($x.joint -ne $z.joint){throw 'Report banks separately'}
        $y=453+56*$i
        $col=if($i -eq 5){$low}elseif($i -eq 2){$high}else{$ink}
        if($i -eq 2){$g.FillRectangle($orange,64,($y-8),1450,49)}
        if($i -eq 5){$g.FillRectangle($green,64,($y-8),1450,49)}
        Write-PlotText $names[$i] 80 $y 23 $col 1
        Write-Cell (Format-Score $x.stability_I) 567 $y 24 $col
        Write-Cell (Format-Score $z.stability_I) 760 $y 24 $col
        Write-Cell (Format-Score $x.rank) 971 $y 24 $col 1
        Write-Cell (Format-Score $z.rank) 1195 $y 24 $col 1
        Write-Cell ($x.joint+' из 24') 1410 $y 24 $col 1
    }
    Write-PlotText '¹ Во всех случаях число успехов совпало в двух архивах. Для прохождения требовалось хотя бы 18 из 24 в каждом.' 67 807 21 $grey
    Write-PlotText 'Совпадение измеряется от −1 до 1. Значение около нуля означает слабое согласие. Выбор минимума снижает оценку.' 67 844 21 $grey
    Write-PlotText '02    Проверка остатка на окнах одинаковой длины' 62 918 33 $ink 1
    Write-PlotText 'Сравнили всё окно ±45 мс и пять ближайших кадров. Доля остатка относится к признакам модели.' 64 975 24 $grey
    Write-PlotHeader 1030 @('Архив','Кадры','Доля остатка','С физической задержкой','Перенос','Знак², p') @(158,371,661,979,1239,1415)
    $i=0
    foreach($b in @('102','99')){
        foreach($w in @('all','five')){
            $v=Get-Value $all $b $w 'Q'
            $test=Get-Value $sig $b $w 'Q'
            $y=1094+56*$i
            $lbl=if($w -eq 'all'){'Все в окне'}else{'Ближайшие пять'}
            Write-Cell ('S'+$b) 158 $y 24 $ink 1
            Write-Cell $lbl 371 $y 23 $ink
            $g.FillRectangle($faint,540,($y+5),123,23)
            $g.FillRectangle($slate,540,($y+5),[int](123*[double]$v.residual_energy),23)
            Write-Cell ((100*[double]$v.residual_energy).ToString('F1',$ru)+' %') 729 $y 23 $slate 1
            Write-Cell (Format-Score $v.physical) 979 $y 24 $ink
            Write-Cell (Format-Score $v.rank) 1239 $y 24 $ink
            Write-Cell (([double]$test.p).ToString('F4',$ru)) 1415 $y 24 $high 1
            $i++
        }
    }
    $g.FillRectangle($faint,64,1347,1450,159)
    Write-PlotText '² Сравнение с 4 095 случайными назначениями знака при неизменных модулях задержек.' 86 1364 23 $ink
    Write-PlotText 'Для остатка ни одно значение p не достигло порога 0,0125. Физический знак не задаёт границу единицы.' 86 1410 22 $ink
    Write-PlotText 'Сходство рассчитано без обучения. Истинные задержки использованы только при оценке.' 86 1455 23 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's108-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
