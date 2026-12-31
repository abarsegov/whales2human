$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s139-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1600,1410)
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
$white=New-PlotBrush '#FFFFFF'
$neutral=New-PlotBrush '#94A8B7'
function Format-Error([double]$n){return $n.ToString('0.000',$ru)}
try{
    $g.Clear([Drawing.Color]::White)
    $table=@(Get-DataTable 'summary')
    $views=@(Get-DataTable 'views')
    if($table.Count -ne 16 -or $views.Count -ne 64){throw 'Missing inputs'}
    Write-PlotText 'ПЕЛЕНГ     /     S139      •      1 440 СИНТЕТИЧЕСКИХ ИМПУЛЬСОВ      /      12 ОТЛОЖЕННЫХ СЕРИЙ' 55 32 21 $low 1
    Write-PlotText 'Точность WhAM не сохранилась в четырёх вариантах' 49 81 50 $ink 1
    Write-PlotText 'Один и тот же импульс измеряли в двух акустических условиях, каждый раз с двумя положениями окна.' 53 161 26 $grey
    Write-PlotText 'Зачёт требует абсолютной ошибки строго меньше 0,25 мс во всех четырёх измерениях.' 53 204 26 $grey
    $panels=@('I','B')
    $names=@('I    Равномерные задержки','B    Баланс по диапазонам')
    $labels=@('A, окно 0 мс','A, окно 30 мс','F, окно 0 мс','F, окно 30 мс','Оба окна A','Оба окна F','Все четыре')
    $xnames=@('A0','A30','F0','F30')
    foreach($p in 0..1){
        $c=$panels[$p]
        $x=54+758*$p
        $g.FillRectangle($faint,$x,284,730,494)
        Write-PlotText $names[$p] ($x+19) 304 26 $ink 1
        Write-PlotText 'В допуске у WhAM, из 720 импульсов' ($x+20) 354 21 $grey
        $h=$table | Where-Object { $_.panel -eq $c -and $_.method -eq 'H' }
        foreach($i in 0..6){
            if($i -lt 4){
                $n=[int]($views | Where-Object { $_.panel -eq $c -and $_.method -eq 'H' -and $_.view -eq $xnames[$i] }).hits
            }elseif($i -eq 4){$n=[int]$h.A}elseif($i -eq 5){$n=[int]$h.F}else{$n=[int]$h.ok}
            $y=410+45*$i
            if($i -gt 3){$y+=19}
            if($i -eq 6){$y+=12}
            $b=$slate
            if($i -gt 3){$b=$low}
            if($i -eq 6){$b=$high}
            Write-PlotText $labels[$i] ($x+20) $y 22 $ink ([int]($i -eq 6))
            $g.FillRectangle($blue,($x+213),($y+6),397,20)
            $g.FillRectangle($b,($x+213),($y+6),[int]($n*397/160),20)
            Write-Cell ([string]$n) ($x+665) ($y-5) 27 $b 1
        }
        $g.DrawLine($base,($x+20),599,($x+703),599)
        Write-Cell '0' ($x+213) 381 17 $grey
        Write-Cell '80' ($x+411) 381 17 $grey
        Write-Cell '160' ($x+610) 381 17 $grey
    }
    Write-PlotText 'A и F имеют одинаковые задержки, но разный шум, фазу, уровень и расписание импульсов.' 53 799 23 $grey
    Write-PlotText 'Попадание в допуск и ошибка в миллисекундах' 51 866 31 $ink 1
    Write-PlotText 'Оба набора объединены. Средняя ошибка учитывает все 5 760 измерений.' 53 917 22 $grey
    $methods=@('H','U','P','D','Z')
    $titles=@('Векторы WhAM','Четыре акустические полосы','Известная формула сигнала','Векторы кодека','Всегда ноль')
    Write-PlotText 'Способ оценки' 56 974 22 $grey 1
    Write-Cell 'Зачёт из 1 440' 694 974 22 $grey 1
    Write-Cell 'Верный знак и зачёт' 976 974 22 $grey 1
    Write-Cell 'Средняя' 1240 974 22 $grey 1
    Write-Cell 'Наибольшая' 1440 974 22 $grey 1
    foreach($i in 0..4){
        $m=$methods[$i]
        $rows=$table | Where-Object { $_.method -eq $m }
        $vals=$views | Where-Object { $_.method -eq $m }
        $n=($rows | Measure-Object -Property ok -Sum).Sum
        $right=($rows | Measure-Object -Property signed -Sum).Sum
        $mx=($rows | ForEach-Object {[double]$_.maximum} | Measure-Object -Maximum).Maximum
        $mae=($vals | ForEach-Object {[double]$_.mae} | Measure-Object -Average).Average
        $y=1020+51*$i
        $color=$ink
        if($i -eq 0){$g.FillRectangle($orange,53,($y-3),1493,47);$color=$high}
        if($i -eq 1){$g.FillRectangle($green,53,($y-3),1493,47);$color=$low}
        Write-PlotText ($m+'   '+$titles[$i]) 57 $y 24 $ink ([int]($i -le 1))
        Write-Cell ([string]$n) 694 $y 25 $color 1
        Write-Cell ([string]$right) 976 $y 25 $ink
        Write-Cell (Format-Error $mae) 1240 $y 25 $ink
        Write-Cell (Format-Error $mx) 1440 $y 25 $ink
    }
    $g.DrawLine($base,53,1288,1546,1288)
    Write-PlotText 'У 1 412 импульсов разброс прогнозов WhAM достиг 0,5 мс. Одновременно попасть в допуск для них уже невозможно.' 54 1314 23 $ink 1
    Write-PlotText 'Веса WhAM заморожены. Оценку задержки обучали по известным значениям на других синтетических сериях.' 54 1356 21 $grey
    $bmp.Save((Join-Path $PSScriptRoot 's139-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($white,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$neutral)+@($fonts.Values)){$v.Dispose()}
}
