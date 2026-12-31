$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s113-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1090)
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
try{
    $g.Clear([Drawing.Color]::White)
    $rows=Get-DataTable 'summary'
    $draws=Get-DataTable 'draws'
    $names=@('WhAM с группировкой','WhAM без группировки','Кодек','Акустическая шкала','Интервал между пиками','Три заданных уровня')
    $arms=@('H','B','D','U','T','K')
    $palette=@($low,$slate,$purple,$slate,$slate,$high)
    Write-PlotText 'ПЕЛЕНГ     /     S113     /     СИНТЕТИЧЕСКИЕ ЗАПИСИ' 62 30 20 $slate 1
    Write-PlotText 'WhAM реагирует на величину задержки внутри диапазонов' 60 74 43 $ink 1
    Write-PlotText 'При этом строгий порог переноса порядка между записями пройден только в 6 наборах из 24. Требовалось 18.' 62 148 25 $grey
    $g.FillRectangle($faint,60,223,1460,63)
    Write-PlotText 'Шкала' 80 235 25 $ink 1
    Write-Cell 'Порядок между наборами X' 583 236 23 $ink 1
    Write-Cell 'Q ≥ 0,64' 901 236 23 $ink 1
    Write-Cell 'Эффект внутри диапазонов F' 1230 236 23 $ink 1
    foreach($x in 410,570,730){$g.DrawLine($grid,$x,339,$x,788)}
    Write-Cell '0' 410 300 19 $grey
    Write-Cell '0,64' 615 300 19 $high 1
    Write-Cell '1' 730 300 19 $grey
    Write-Cell 'из 24' 901 300 19 $grey
    foreach($x in 1010,1110,1210,1310,1410){
        $g.DrawLine($grid,$x,339,$x,788)
        $label=(($x-1210)/400).ToString('0.##',$ru)
        Write-Cell $label $x 300 19 $grey
    }
    $g.DrawLine($base,1210,339,1210,788)
    for($i=0;$i -lt $arms.Count;$i++){
        $a=$arms[$i]
        $s=@($rows | Where-Object {$_.arm -eq $a})
        $v=@($draws | Where-Object {$_.arm -eq $a})
        if($s.Length -ne 1 -or $v.Length -ne 24){throw 'Wrong rows'}
        $row=$s[0]
        $cy=370+76*$i
        $br=$palette[$i]
        $g.DrawLine($grid,63,($cy+38),1515,($cy+38))
        Write-PlotText $names[$i] 76 ($cy-17) 23 $br 1
        $g.FillRectangle($faint,410,($cy-10),320,20)
        $g.FillRectangle($br,410,($cy-10),[int](320*[double]$row.X),20)
        Write-Cell (([double]$row.X).ToString('0.000',$ru)) 783 ($cy-16) 22 $br 1
        Write-Cell $row.successes 901 ($cy-18) 25 $br 1
        foreach($d in $v){
            if([Math]::Abs([double]$d.F) -gt .5){throw 'Scale exceeded'}
            $x=1210+[int](400*[double]$d.F)
            $y=$cy+7*(([int]$d.draw % 5)-2)
            $g.FillEllipse($br,($x-4),($y-4),8,8)
        }
        $x=1210+[int](400*[double]$row.F)
        $g.FillRectangle($ink,($x-4),($cy-19),8,38)
        $g.DrawRectangle($halo,($x-4),($cy-19),8,38)
        Write-Cell (([double]$row.F).ToString('+0.000;-0.000;0.000',$ru)) 1465 ($cy-15) 21 $ink 1
    }
    $g.DrawLine($goal,615,333,615,788)
    Write-PlotText 'X учитывает худшее из четырёх сочетаний знаков в каждой записи. Штриховая линия показывает порог переноса.' 62 819 22 $grey
    Write-PlotText 'F сравнивает пары одного знака внутри одной трети диапазона 0–5 мс. Точка — набор, тёмная черта — среднее.' 62 859 22 $grey
    Write-PlotText 'При F < 0 оценка чаще снижается с ростом задержки по модулю. Направление шкалы заранее не задавалось.' 62 899 22 $grey
    $g.FillRectangle($faint,60,966,1460,82)
    Write-PlotText 'Трёхуровневый контроль проходит проверку грубого порядка, хотя внутри каждого диапазона он постоянен.' 81 990 24 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's113-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
