$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s129-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1280)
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

function Get-Bump([double]$z){
    if([math]::Abs($z) -ge 1.0){return 0.0}
    return [math]::Exp(1-1/(1-$z*$z))
}
function Get-X([double]$r){return [int][math]::Round(151+1300*$r)}
function Get-Y([double]$p){return [int][math]::Round(562-315*$p)}
function Get-LowerY([double]$p){return [int][math]::Round(1073-242*($p-.08)/.04)}
$direct=[Drawing.Pen]::new($low,5)
$reverse=[Drawing.Pen]::new($purple,5)
$reverse.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash
$reference=[Drawing.Pen]::new($high,4)
$reference.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash
try{
    $data=Get-Content -LiteralPath (Join-Path $PSScriptRoot 's129-values.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    $g.Clear([Drawing.Color]::White)
    Write-PlotText 'ПЕЛЕНГ    /    S129     •     МАТЕМАТИЧЕСКИЙ ПРИМЕР' 54 26 20 $low 1
    Write-PlotText 'Разные процессы с одним законом для кодов задержки' 50 62 47 $ink 1
    Write-PlotText 'Код сохраняет знак и диапазон величины. Первый диапазон в этой проверке простирается от нуля до 125 мкс.' 55 130 25 $grey
    Write-PlotText '1    У самого нуля графики расходятся' 53 197 31 $ink 1
    $g.DrawLine($reference,905,220,958,220)
    Write-PlotText 'Скачок G' 968 201 23 $high 1
    $g.DrawLine($direct,1147,220,1200,220)
    Write-PlotText 'Гладкий процесс K' 1211 201 23 $low 1
    Write-PlotText 'Вероятность положительного знака у следующей задержки' 138 239 22 $grey
    foreach($j in @(1,3,5,7,9)){
        $y=Get-Y ($j/10)
        $g.DrawLine($grid,151,$y,1451,$y)
        Write-Cell (($j*10).ToString()+' %') 93 ($y-16) 21 $grey
    }
    foreach($j in @(-45,-30,-15,0,15,30,45)){
        $x=Get-X (($j+45)/90)
        $g.DrawLine($grid,$x,279,$x,543)
        Write-Cell ($j.ToString()) $x 556 21 $grey
    }
    $r=125000/4096
    $sum=0.0
    $l=Get-X .5
    $v=Get-Y .5
    for($j=1;$j -le 900;$j++){
        $xx=$j/20
        $x=Get-X (.5+$xx/90)
        $sum+=(Get-Bump (($xx-.025)/$r))*.05
        $p=.5-.4*[math]::Min(1.0,2.0*$sum/($r*$data.I))
        if($j -eq 305 -and ($p -le .11 -or $p -ge .31)){throw 'ramp midpoint'}
        $y=Get-Y $p
        $g.DrawLine($direct,$l,$v,$x,$y)
        $g.DrawLine($direct,(1602-$l),(809-$v),(1602-$x),(809-$y))
        $l=$x
        $v=$y
    }
    if([math]::Abs(2.0*$sum/($r*$data.I)-1.0) -gt .000001){throw 'ramp normalization'}
    $g.DrawLine($reference,151,(Get-Y .9),801,(Get-Y .9))
    $g.DrawLine($reference,801,(Get-Y .1),1451,(Get-Y .1))
    Write-Cell 'Текущая задержка, наносекунды' 801 590 22 $ink 1
    Write-PlotText 'У K переход сглажен в пределах ±30,52 нс. На уровне кодов различие скрыто внутри двух ближайших к нулю интервалов.' 55 646 23 $grey
    $g.DrawLine($base,56,704,1520,704)
    Write-PlotText '2    Дальше от нуля у K важен порядок событий' 53 733 31 $ink 1
    $g.DrawLine($direct,952,753,1002,753)
    Write-PlotText 'Вперёд' 1010 736 23 $low 1
    $g.DrawLine($reverse,1172,753,1226,753)
    Write-PlotText 'Назад во времени' 1235 736 23 $purple 1
    Write-PlotText 'Вероятность положительного знака у следующей или предыдущей задержки при заданной текущей' 138 790 22 $grey
    foreach($j in @(8,9,10,11,12)){
        $y=Get-LowerY ($j/100)
        $g.DrawLine($grid,151,$y,1451,$y)
        Write-Cell ($j.ToString()+' %') 93 ($y-16) 21 $grey
    }
    foreach($j in @(0,25,50,75,100,125)){
        $x=Get-X ($j/125)
        $g.DrawLine($grid,$x,831,$x,1073)
        $label=if($j -eq 0){'0,031'}else{$j.ToString()}
        Write-Cell $label $x 1083 21 $grey
    }
    $dline=[System.Collections.Generic.List[Drawing.PointF]]::new()
    $rline=[System.Collections.Generic.List[Drawing.PointF]]::new()
    for($j=0;$j -le 1300;$j++){
        $t=[math]::Max(.031/125.,$j/1300)
        $corr=([double]$data.c1)*(Get-Bump (12*$t-2))+([double]$data.c2)*(Get-Bump (12*$t-4))
        $dev=([double]$data.A)*((Get-Bump (12*$t-6))-2*(Get-Bump (12*$t-8))+(Get-Bump (12*$t-10)))
        $dline.Add([Drawing.PointF]::new((151+$j),(Get-LowerY (.1-.4*($corr+$dev)))))
        $rline.Add([Drawing.PointF]::new((151+$j),(Get-LowerY (.1-.4*($corr-$dev)))))
    }
    $g.DrawLines($direct,$dline.ToArray())
    $g.DrawLines($reverse,$rline.ToArray())
    $g.DrawLine($reference,151,(Get-LowerY .10),1451,(Get-LowerY .10))
    Write-Cell 'Текущая положительная задержка, микросекунды' 801 1118 22 $ink 1
    Write-PlotText 'Оба графика показывают точную задержку до разбиения. Для G вероятность в нижнем графике всегда равна 10 %.' 55 1180 23 $grey
    Write-PlotText 'После разбиения любая последовательность кодов имеет одну и ту же вероятность при G и K независимо от её длины.' 55 1222 23 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's129-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$direct,$reverse,$reference)+@($fonts.Values)){$v.Dispose()}
}
