$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s115-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1560,1290)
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
$main=[Drawing.Pen]::new($low,6)
$accent=[Drawing.Pen]::new($high,6)
$other=[Drawing.Pen]::new($slate,6)
try{
    $g.Clear([Drawing.Color]::White)
    $data=Get-DataTable 'summary'
    $obs=Get-DataTable 'observed'
    $lock=Get-Content -LiteralPath (Join-Path $PSScriptRoot 's115-lock.json') -Raw -Encoding utf8 | ConvertFrom-Json
    Write-PlotText 'ПЕЛЕНГ     /     S115     /     СИНТЕТИЧЕСКИЕ ДАННЫЕ' 55 29 20 $slate 1
    Write-PlotText 'Различение ступеней зависит от ошибки второго измерения' 52 74 45 $ink 1
    Write-PlotText 'Проверяем, сохраняется ли связь двух измерений внутри предполагаемых групп. Для каждого условия взято 256 серий.' 55 144 23 $grey
    $g.FillRectangle($faint,54,218,1450,75)
    Write-PlotText 'Условие' 70 239 23 $ink 1
    Write-Cell 'Связь внутри групп |W|' 784 239 23 $ink 1
    Write-Cell 'Выбраны' 1190 222 22 $ink 1
    Write-Cell 'ступени' 1190 253 22 $ink 1
    Write-Cell 'Прошли все' 1394 222 22 $ink 1
    Write-Cell 'проверки' 1394 253 22 $ink 1
    foreach($i in 0,1,2,3,4){
        $x=565+115*$i
        $g.DrawLine($grid,$x,345,$x,891)
        Write-Cell (($i/10).ToString('0.0',$ru)) $x 303 19 $slate
    }
    $cut=565+[int](1150*$lock.threshold)
    $g.DrawLine($goal,$cut,342,$cut,891)
    $labels=@('Три уровня','Плавная кривая с тем же распределением','Три уровня, ошибка измерения ×4','Плавная кривая, ошибка измерения ×4','Три уровня, шум попал в оба измерения','Крутой непрерывный переход','Линейная зависимость','Общий гауссов шум','Независимый шум','Пары событий сдвинуты на один шаг')
    $arms=@('P','Q','P20','Q20','C','J','L','G','N','O')
    for($i=0;$i -lt 10;$i++){
        $r=@($data|Where-Object {$_.arm -eq $arms[$i]})
        if($r.Length -ne 1){throw 'Missing row'}
        $r=$r[0]
        $br=$slate
        $pn=$other
        if($i -lt 2){$br=$low;$pn=$main}
        if($i -ge 2 -and $i -le 5){$br=$high;$pn=$accent}
        $cy=371+54*$i
        $g.DrawLine($grid,58,($cy+27),1502,($cy+27))
        Write-PlotText $labels[$i] 68 ($cy-16) 21 $br 1
        $l=565+[int](1150*[double]$r.abs_lo)
        $m=565+[int](1150*[double]$r.abs_mid)
        $h=565+[int](1150*[double]$r.abs_hi)
        if($h -gt 1025){throw 'Scale'}
        $g.DrawLine($pn,$l,$cy,$h,$cy)
        $g.FillEllipse($br,($m-9),($cy-9),18,18)
        $g.DrawEllipse($halo,($m-9),($cy-9),18,18)
        Write-Cell $r.voteP 1190 ($cy-17) 25 $br 1
        Write-Cell $r.screen 1394 ($cy-17) 25 $br 1
    }
    Write-PlotText 'Точка показывает медиану, отрезок охватывает средние 50% серий. Слева от порога 0,172 тест выбирает ступени.' 54 923 22 $grey
    Write-PlotText 'В последней колонке дополнительно требуются общая связь, повторяемость меток и редкие значения между группами.' 54 961 22 $grey
    $g.FillRectangle($faint,54,1043,1450,199)
    if($obs[0].arm -ne 'H' -or $obs[4].arm -ne 'Hshift'){throw 'Archive order'}
    Write-PlotText 'Проверка на сохранённых оценках WhAM' 77 1060 27 $ink 1
    $matched=([math]::Abs([double]$obs[0].W)).ToString('0.000',$ru)
    $shifted=([math]::Abs([double]$obs[4].W)).ToString('0.000',$ru)
    Write-PlotText ("При верной привязке |W| = "+$matched+". При сдвиге акустической оценки на одно событие |W| = "+$shifted+".") 78 1110 24 $ink
    Write-PlotText 'Обе оценки получены из одной записи. Общий шум способен изменить вывод. Признавать три единицы' 78 1154 23 $slate
    Write-PlotText 'по результатам этого опыта нельзя.' 78 1188 23 $slate
    $bmp.Save((Join-Path $PSScriptRoot 's115-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($main,$accent,$other,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
