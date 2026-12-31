$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s123-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1140)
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
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S123                                  СИНТЕТИЧЕСКИЕ ДАННЫЕ     •     31.12.2026' 57 32 21 $low 1
    Write-PlotText 'При малых задержках WhAM чаще пропускает знак' 55 75 47 $ink 1
    Write-PlotText 'Знак задаёт порядок частотных полос в импульсе. Для ответа требовалось согласие шести измерений.' 59 152 25 $grey
    Write-PlotText '1  /  Результат для 1 440 событий с независимыми знаками' 58 226 30 $ink 1
    Write-PlotText 'Модуль задержки' 60 292 21 $grey 1
    Write-Cell 'Всего' 318 292 21 $grey 1
    Write-Cell 'Доля всех событий в диапазоне' 671 292 21 $grey 1
    Write-Cell 'Верно' 1002 292 21 $low 1
    Write-Cell 'Ошибка' 1112 292 21 $high 1
    Write-Cell 'Без ответа' 1245 292 21 $grey 1
    Write-Cell 'Акустика¹' 1432 292 21 $purple 1
    $records=Get-DataTable 'ranges'
    $i=0
    foreach($r in ($records | Where-Object {$_.arm -eq 'all' -and $_.scope -eq 'bin'})){
        $u=$records | Where-Object {$_.arm -eq 'U' -and $_.scope -eq 'bin' -and $_.hi_us -eq $r.hi_us}
        $y=353+$i*71
        $g.DrawLine($grid,60,$y-14,1520,$y-14)
        Write-PlotText ('('+$r.lo_us+' – '+$r.hi_us+'] мкс') 61 $y 23 $ink
        Write-Cell $r.total 318 $y 25 $ink 1
        $w=540.0/[int]$r.total
        $g.FillRectangle($blue,401,($y-1),540,36)
        $g.FillRectangle($low,401.0,($y-1),($w*[int]$r.correct),36.0)
        $g.FillRectangle($high,(401.0+$w*[int]$r.correct),($y-1),($w*[int]$r.wrong),36.0)
        Write-Cell $r.correct 1002 $y 25 $low 1
        Write-Cell $r.wrong 1112 $y 25 $high 1
        Write-Cell $r.unanswered 1245 $y 25 $grey 1
        Write-Cell ($u.correct+' / '+$u.total) 1432 $y 25 $purple 1
        $i++
    }
    Write-PlotText '¹ Число верных ответов у четырёхполосного акустического метода. Он дал ответ на каждое событие.' 59 628 22 $grey
    $g.FillRectangle($faint,48,702,1484,328)
    Write-PlotText '2  /  Сколько информации о двух законах осталось бы при пропуске знаков?' 73 722 29 $ink 1
    Write-PlotText 'Идеальный наблюдатель знает все модули задержки и точные знаки за пределами пропуска.' 75 770 23 $grey
    $i=0
    foreach($r in (Get-DataTable 'information')){
        $x=84+$i*364
        $t=if($i -eq 0){'Все знаки известны'}else{'Пропуск до '+$r.cut_us+' мкс'}
        Write-PlotText $t $x 835 23 $ink
        $v=[double]$r.retained
        $g.FillRectangle($blue,($x+3),882,297,17)
        $g.FillRectangle($slate,($x+3),882,(297.0*$v),17)
        Write-PlotText (($v*100).ToString('0.0',$ru)+' %') $x 902 34 $ink 1
        $i++
    }
    Write-PlotText 'Показана доля исходной дивергенции KL с учётом связей через пропуски. Это расчёт для генератора.' 75 974 22 $grey
    Write-PlotText 'Ни один из трёх тестов вблизи нуля не прошёл. Дискретность структуры не установлена.' 58 1062 26 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's123-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
