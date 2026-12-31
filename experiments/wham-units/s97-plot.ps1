$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s97-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1490)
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





$sums=@(Get-DataTable 'summary')
$rare=@(Get-DataTable 'occupancy' | Where-Object {$_.arm -eq 'U' -and $_.panel -eq 'R' -and $_.n -eq '300'} | Sort-Object @{Expression={[int]$_.draw}})
if($rare.Length -ne 9){throw 'R'}
function Write-Horizon([int]$x,[int]$y,$row){
    $n=[int]$row.survives
    $d=[int]$row.selected
    $g.FillRectangle($faint,$x,($y+9),238,18)
    $brush=if($row.panel -eq 'G'){$low}else{$high}
    if($n -gt 0){$g.FillRectangle($brush,$x,($y+9),[int](238*$n/$d),18)}
    Write-PlotText ("$n / $d") ($x+250) $y 24 $ink 1
}
try{
    $g.Clear([Drawing.Color]::White)
    Write-PlotText 'ПЕЛЕНГ     /     WHAM     /     S97                                    СИНТЕТИЧЕСКАЯ ПРОВЕРКА     •     31 ДЕКАБРЯ 2026 UTC' 63 36 20 $slate 1
    Write-PlotText 'Сохранился ли разрыв на новых записях?' 60 82 49 $ink 1
    Write-PlotText 'Границы найдены в S96 и зафиксированы до теста. Каждое новое событие учитывается один раз.' 63 158 26 $grey
    Write-PlotText '1     Сколько раз центральный интервал остался пустым' 62 227 33 $ink 1
    Write-PlotText 'В R каждое событие с вероятностью 5 % попадает между группами. Проверяем 9 ложных разрывов из S96.' 64 283 23 $grey
    Write-PlotHeader 343 @('Вход','60 событий','300 событий','Точные задержки, 300') @(244,666,1046,1350)
    $labels=@('Две группы  ·  G','Редкие замены  ·  R','Сплошной диапазон  ·  F')
    for($i=0;$i -lt 3;$i++){
        $panel='GRF'[$i].ToString()
        $y=411+70*$i
        $u=@($sums|Where-Object { $_.panel -eq $panel -and $_.arm -eq 'U' })
        $latent=($sums|Where-Object { $_.panel -eq $panel -and $_.arm -eq 'L' -and $_.n -eq '300' })
        Write-PlotText $labels[$i] 65 $y 26 $ink 1
        Write-Horizon 497 $y $u[0]
        Write-Horizon 884 $y $u[1]
        Write-Cell ("{0} / {1}" -f $latent.survives,$latent.selected) 1352 $y 26 $ink 1
    }
    Write-PlotText 'Попадания в центральный интервал на 300 событиях для каждого из девяти повторов R' 65 633 24 $ink 1
    for($i=0;$i -lt 9;$i++){
        $x=146+159*$i
        $row=$rare[$i]
        $brush=if([int]$row.hits -eq 0){$orange}else{$green}
        $g.FillRectangle($brush,($x-68),691,137,58)
        Write-Cell $row.hits $x 699 29 $ink 1
        Write-Cell ("R{0:d2}" -f [int]$row.draw) $x 758 19 $grey
    }
    $results=@(Get-DataTable 'transfer')
    $v=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 's97-probe-gates.json')|ConvertFrom-Json
    Write-PlotText '2     Можно ли предсказать сторону заданной границы?' 62 827 33 $ink 1
    Write-PlotText 'Успешные повторы из 24. В каждой из четырёх проверок нужны AUC ≥ 0,80 и сбалансированная точность ≥ 0,75.' 63 890 23 $grey
    Write-PlotHeader 946 @('Метод','Две группы','Редкие замены','Сплошной диапазон','Худшая AUC¹ на G') @(256,574,806,1070,1360)
    $labels=@('WhAM, блок 10','Кодек','Интервалы между пиками','WhAM, метки перемешаны','Проверка знака по акустике')
    for($i=0;$i -lt 5;$i++){
        $a='HDTXU'[$i].ToString()
        $y=1008+54*$i
        if($i -eq 0){$g.FillRectangle($blue,63,($y-6),1452,45)}
        Write-PlotText $labels[$i] 80 $y 23 $ink 1
        for($j=0;$j -lt 3;$j++){
            $p='GRF'[$j].ToString()
            $row=$results | Where-Object { $_.arm -eq $a -and $_.panel -eq $p }
            Write-Cell $row.success @(574,806,1070)[$j] $y 25 $ink 1
            if($j -eq 0){
                $auc=if([int]$row.defined -eq 0){'—'}else{([double]$row.mean_worst_auc).ToString('F3',$ru)}
                Write-Cell $auc 1360 $y 24 $slate 1
            }
        }
    }
    Write-PlotText '¹ Среднее по повторам от наименьшей AUC в четырёх сравнениях. Последняя строка сверяет знак с генератором.' 63 1294 22 $grey
    Write-PlotText ("Число серий с достаточным количеством пиков в обеих шумовых записях — {0} из 24." -f $v.noise) 63 1342 23 $grey
    Write-PlotText 'Акустическая подсказка задана заранее. Успешный прогноз сам по себе не доказывает дискретность.' 62 1411 24 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's97-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
