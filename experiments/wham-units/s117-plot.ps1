$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
$bmp=[System.Drawing.Bitmap]::new(1550,1150)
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
$dark=New-PlotBrush '#08596A'
$cyan=New-PlotBrush '#32A7A0'
$light=New-PlotBrush '#9ADBCB'
$red=New-PlotBrush '#DE5427'
$palette=@($ink,$dark,$cyan,$light,$red)
try{
    $g.Clear([Drawing.Color]::White)
    $b=[IO.File]::ReadAllBytes((Join-Path $PSScriptRoot 's117-grid.bin'))
    if($b.Length -ne 388800){throw 'Grid length'}
    Write-PlotText 'ПЕЛЕНГ     /     S117     /     СИНТЕТИЧЕСКИЕ ЗАПИСИ' 58 27 20 $slate 1
    Write-PlotText 'Две общие границы не объяснили отклик WhAM' 55 72 48 $ink 1
    Write-PlotText 'Расположили 720 событий по модулю задержки. Каждая точка показывает, где можно поставить две границы.' 58 149 25 $grey
    Write-PlotText 'Выше — дальше вторая граница, правее — дальше первая. Оранжевым отмечены варианты, которые остались возможны.' 58 193 23 $grey
    $labels=@('WhAM с группировкой','Кодек','Три заданных уровня')
    $nums=@('0','31 773','11 265')
    for($k=0;$k -lt 3;$k++){
        $x=119+483*$k
        $y=338
        Write-Cell $labels[$k] ($x+180) 264 28 $ink 1
        foreach($i in 0,180,360){
            Write-Cell ([string](2*$i)) ($x-35) ($y+344-$i) 19 $grey
            Write-Cell ([string](2*$i)) ($x+$i) ($y+368) 19 $grey
        }
        $g.DrawLine($base,($x-2),$y,($x-2),($y+362))
        $g.DrawLine($base,($x-2),($y+362),($x+360),($y+362))
        $offset=129600*$k
        for($cy=0;$cy -lt 360;$cy++){
            for($cx=0;$cx -lt (360-$cy);$cx++){
                $id=$b[$offset+360*$cy+$cx]
                if($id -gt 0){$bmp.SetPixel(($x+$cx),($y+$cy),$palette[$id].Color)}
            }
        }
        $br=if($k -eq 0){$low}else{$high}
        Write-Cell $nums[$k] ($x+270) 557 42 $br 1
        Write-Cell 'осталось' ($x+270) 618 21 $grey
        Write-Cell 'из 258 121' ($x+270) 647 21 $grey
    }
    $legend=@('p ≤ 10⁻²⁰','до 10⁻⁸','до 0,0125','не исключено')
    $xp=@(298,535,752,1003)
    for($i=0;$i -lt 4;$i++){
        $g.FillRectangle($palette[$i+1],$xp[$i],788,31,24)
        Write-PlotText $legend[$i] ($xp[$i]+42) 783 22 $ink 1
    }
    Write-PlotText 'Для каждой пары границ берём большее p из двух положений окна. Разные направления связи тоже оставляют' 58 854 22 $grey
    Write-PlotText 'вариант возможным. Если пиксель объединяет несколько вариантов, показан наименее убедительный результат.' 58 889 22 $grey
    $g.FillRectangle($faint,57,971,1436,128)
    Write-PlotText 'При любом разбиении рост модуля задержки был связан со снижением оценки WhAM внутри интервалов.' 80 993 24 $ink 1
    Write-PlotText 'Проверка касается одной синтетической зависимости. Она не устанавливает число единиц в звуках кашалотов.' 80 1040 23 $ink
    $bmp.Save((Join-Path $PSScriptRoot 's117-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($dark,$cyan,$light,$red,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
