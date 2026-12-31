$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s138-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1600,1400)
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
$muted=New-PlotBrush '#EBEFF3'
$colPen=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#006F79'),3)
$dotPen=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#8752A7'),3)
$jumpPen=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#C74419'),3)
function Get-Response([string]$key,[double]$value){
    $radius=[Math]::Abs($value)
    $side=[Math]::Sign($value)
    if($key -eq 'S'){return ($value+0.75*$value/[Math]::Sqrt($value*$value+0.03515625))}
    if($key -eq 'J'){return ($value+0.75*$side)}
    $width=1.0/64
    $u=[Math]::Max(0.0,[Math]::Min(1.0,($radius-3*$width)/$width))
    $w=$u-[Math]::Pow($u,3)+0.5*[Math]::Pow($u,4)
    return $side*($radius+4*([Math]::Min($radius,3*$width)+$width*$w))
}
try{
    $g.Clear([Drawing.Color]::White)
    $points=@(Get-DataTable 'points')
    $rows=@(Get-DataTable 'scalar')
    if($points.Count -ne 30 -or $rows.Count -ne 5){throw 'Missing scalar controls'}
    Write-PlotText 'ПЕЛЕНГ     /     S138      •      ПРОВЕРКА ПРАВИЛА НА ТОЧНЫХ ЗАДЕРЖКАХ' 54 39 22 $low 1
    Write-PlotText 'Плавная кривая тоже получает метку «скачок»' 49 86 51 $ink 1
    Write-PlotText 'Три закона изменения задержки. В каждой серии правило видит только шесть отмеченных точек.' 53 169 27 $grey
    $titles=@('S   Плавное насыщение','F   Плавный контрпример','J   Настоящий скачок')
    $panels=@('S','F','J')
    $pens=@($colPen,$dotPen,$jumpPen)
    $brushes=@($low,$purple,$high)
    foreach($p in 0..2){
        $x=52+507*$p
        $cx=$x+251
        $cy=440
        $key=$panels[$p]
        $g.FillRectangle($faint,$x,236,479,501)
        Write-PlotText $titles[$p] ($x+16) 259 26 $ink 1
        $g.DrawLine($base,$cx,318,$cx,568)
        $g.DrawLine($base,($x+53),$cy,($x+460),$cy)
        foreach($mark in @(-1,1)){
            $g.DrawLine($grid,($x+54),($cy-91*$mark),($x+461),($cy-91*$mark))
            Write-PlotText ([string]$mark) ($x+12) ($cy-91*$mark-14) 19 $grey
        }
        $pen=$pens[$p]
        foreach($side in @(-1,1)){
            $last=$null
            for($q=0;$q -le 216;$q++){
                $v=[double]$side*$q/384.0
                $xx=$cx+343*$v
                $yy=$cy-91*(Get-Response $key $v)
                if($key -eq 'J' -and $q -eq 0){$yy=$cy-91*0.75*$side}
                if($null -ne $last){$g.DrawLine($pen,[float]$last[0],[float]$last[1],[float]$xx,[float]$yy)}
                $last=@($xx,$yy)
            }
        }
        foreach($pt in ($points | Where-Object {$_.curve -eq $key})){
            $xx=$cx+343*[double]$pt.x
            $yy=$cy-91*[double]$pt.delay
            $g.FillEllipse($brushes[$p],[float]($xx-7),[float]($yy-7),14,14)
            $g.DrawEllipse($halo,[float]($xx-7),[float]($yy-7),14,14)
        }
        Write-Cell '−0,56' ($cx-191) 580 19 $grey
        Write-Cell '0' $cx 580 19 $grey
        Write-Cell '+0,56' ($cx+191) 580 19 $grey
        $row=$rows | Where-Object {$_.curve -eq $key}
        $ratio=([double]$row.c1/[double]$row.c3).ToString('0.000',$ru)
        Write-Cell ('Отношение расстояний   '+$ratio) ($x+239) 632 22 $ink
        $label='Плавно'
        $brush=$low
        if($row.call -eq 'J'){ $brush=$high; $label='Скачок' }
        Write-Cell ('Решение    '+$label) ($x+239) 674 26 $brush 1
    }
    Write-PlotText 'Обе оси в мс. По горизонтали — заданное значение, по вертикали — задержка. У S и F максимальный наклон одинаков.' 54 764 22 $grey
    Write-PlotText 'Отношение расстояний сравнивает две внутренние пары точек. У F и J выполнены все три условия правила.' 54 804 22 $grey
    $g.DrawLine($base,53,861,1546,861)
    Write-PlotText 'Когда измерения уже могут совпасть' 51 896 35 $ink 1
    Write-PlotText 'Расстояние между ближайшими к нулю точками при ошибке до ±0,25 мс на каждую точку' 54 953 24 $grey
    $g.FillRectangle($green,124,1033,675,64)
    $g.FillRectangle($orange,799,1033,600,64)
    Write-Cell 'Плавная кривая с наклоном до 5' 462 1048 24 $low 1
    Write-Cell 'Заданный скачок 1,5 мс' 1099 1048 24 $high 1
    $g.DrawLine($strong,799,1005,799,1110)
    foreach($p in @(124,1399)){
        $g.DrawLine($base,$p,1096,$p,1110)
    }
    Write-Cell '0' 124 1118 22 $grey
    Write-Cell '1,125 мс' 799 1118 26 $ink 1
    Write-Cell '2,125 мс' 1399 1118 22 $grey
    Write-Cell 'Здесь диапазоны соприкасаются' 799 1166 23 $ink
    Write-PlotText 'Другая плавная кривая B и скачок J могут дать одинаковые значения во всех шести точках при такой ошибке.' 54 1225 23 $grey
    $g.FillRectangle($faint,53,1295,1495,72)
    Write-PlotText 'Проверка относится к физическим задержкам. Прогон WhAM остановлен до измерений из-за ошибки совмещения окон.' 70 1314 22 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's138-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($white,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$neutral,$muted,$colPen,$dotPen,$jumpPen)+@($fonts.Values)){$v.Dispose()}
}
