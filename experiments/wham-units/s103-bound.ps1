$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s103-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1170)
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





function Get-PlotX([double]$n) { return [int](158+10.73*$n) }
function Get-PlotY([double]$p) { return [int](883-574*$p) }
$curve=[Drawing.Pen]::new([Drawing.ColorTranslator]::FromHtml('#006F79'),6)
try {
    $g.Clear([Drawing.Color]::White)
    $data=@(Get-DataTable 'affine')
    Write-PlotText 'ПЕЛЕНГ    /    S103                                          АНАЛИТИЧЕСКАЯ ГРАНИЦА    •    31 ДЕКАБРЯ 2026' 62 35 22 $low 1
    Write-PlotText 'Когда неизвестны ноль и масштаб задержки' 62 87 51 $ink 1
    Write-PlotText 'Насколько точно можно выделить события в пределах ±125 мкс от нуля по относительным значениям?' 64 173 26 $grey
    Write-PlotText 'Наилучшее значение меньшей из двух долей — точности и полноты' 64 251 28 $ink 1
    foreach($pct in @(0,20,40,50,60,80,100)){
        $y=Get-PlotY ($pct/100)
        $pen=if($pct -in @(50,80)){$weak}else{$grid}
        $g.DrawLine($pen,158,$y,1446,$y)
        Write-Cell ($pct.ToString()+' %') 94 ($y-17) 22 $slate
    }
    foreach($tick in @(0,20,40,60,80,100,120)){
        $x=Get-PlotX $tick
        $g.DrawLine($grid,$x,309,$x,883)
        Write-Cell ([string]$tick) $x 898 22 $slate
    }
    $previous=$null
    foreach($row in $data){
        $pt=[Drawing.Point]::new((Get-PlotX $row.events),(Get-PlotY $row.best_min_precision_recall))
        if($null -ne $previous){$g.DrawLine($curve,$previous,$pt)}
        $previous=$pt
    }
    foreach($n in @(30,32,100)){
        $val=($data|Where-Object {[int]$_.events -eq $n}).best_min_precision_recall
        $px=Get-PlotX $n
        $py=Get-PlotY $val
        $color=if($n -eq 30){$high}else{$low}
        $g.FillEllipse($color,$px-10,$py-10,20,20)
        $g.DrawEllipse($halo,$px-10,$py-10,20,20)
        $txt=([double]$val*100).ToString('F2',$ru)+' %'
        if($n -eq 30){
            $g.DrawLine($strong,$px+9,$py+10,$px+63,$py+70)
            Write-PlotText ('30 событий   ·   '+$txt) ($px+77) ($py+51) 27 $high 1
        }elseif($n -eq 32){
            $g.DrawLine($strong,$px-7,$py-12,$px-45,$py-75)
            Write-PlotText ('32 события   ·   '+$txt) 188 ($py-126) 26 $low 1
        }else{
            $g.DrawLine($strong,$px+5,$py+11,$px+32,$py+82)
            Write-PlotText ('100 событий   ·   '+$txt) 1080 ($py+90) 26 $low 1
        }
    }
    Write-Cell 'Число событий в одной записи' 800 944 25 $ink 1
    $g.FillRectangle($blue,63,1011,1451,111)
    Write-PlotText 'Условия расчёта — независимые равномерные задержки от −5 до +5 мс без ошибки измерения.' 83 1027 24 $ink 1
    Write-PlotText 'В каждой записи доступны только относительные значения. Это теоретическая модель без данных WhAM.' 83 1068 23 $ink
    $curve.Dispose()
    $bmp.Save((Join-Path $PSScriptRoot 's103-bound.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
