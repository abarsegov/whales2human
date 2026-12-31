$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s109-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1590)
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





function Format-Score([string]$n){if([math]::Abs([double]$n) -lt 0.000005){return '0,00000'};return ([double]$n).ToString('F5',$ru).Replace('-','−')}
function Get-Value($data,[string]$b,[string]$w,[string]$a){
    $v=@($data|Where-Object { $_.bank -eq $b -and $_.support -eq $w -and $_.arm -eq $a })
    if($v.Length -ne 1){throw 'Expected one row'}
    return $v[0]
}
$curve=New-Object Drawing.Pen -ArgumentList ([Drawing.ColorTranslator]::FromHtml('#007D83')),5
$steep=New-Object Drawing.Pen -ArgumentList ([Drawing.ColorTranslator]::FromHtml('#C74419')),4
$step=New-Object Drawing.Pen -ArgumentList ([Drawing.ColorTranslator]::FromHtml('#576C8C')),3
$step.DashStyle=[Drawing.Drawing2D.DashStyle]::Dash
try{
    $g.Clear([System.Drawing.Color]::White)
    $all=Get-DataTable 'summary'
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S109                                  СИНТЕТИЧЕСКИЕ ЗАПИСИ    •    31 ДЕКАБРЯ 2026' 62 31 22 $low 1
    Write-PlotText 'Может ли плавный переход выглядеть как скачок?' 60 83 48 $ink 1
    Write-PlotText 'Сравниваем три зависимости от одной и той же задержки. Для резкого, но плавного перехода' 64 163 25 $grey
    Write-PlotText 'изменение сосредоточено в области, куда редко попадают измерения.' 64 200 25 $grey
    Write-PlotText '01    Как меняется отклик около нуля' 62 268 32 $ink 1
    Write-PlotText 'Задержка в микросекундах. Показана центральная часть диапазона от −5000 до +5000 мкс.' 64 317 23 $grey
    $g.FillRectangle($faint,110,390,905,290)
    foreach($v in @(-300,-200,-100,0,100,200,300)){
        $lx=562+1.5*$v
        $g.DrawLine($base,[float]$lx,390,[float]$lx,680)
        Write-Cell ($v.ToString().Replace('-','−')) $lx 687 21 $grey
    }
    $g.DrawLine($base,110,535,1015,535)
    Write-Cell '+1' 82 403 20 $grey
    Write-Cell '0' 82 522 20 $grey
    Write-Cell '−1' 82 642 20 $grey
    foreach($k in @(40,400)){
        $pen=if($k -eq 40){$curve}else{$steep}
        $points=[Drawing.PointF[]]::new(901)
        for($i=0;$i -le 900;$i++){
            $points[$i]=[Drawing.PointF]::new([float](112+$i),[float](535-120*[math]::Tanh($k*($i-450)/7500)))
        }
        $g.DrawLines($pen,$points)
    }
    $g.DrawLine($step,112,655,561,655)
    $g.DrawLine($step,563,415,1012,415)
    $g.DrawLine($step,562,415,562,655)
    $g.DrawLine($curve,1075,431,1154,431)
    Write-PlotText 'Плавный, tanh(40x)' 1173 412 24 $ink
    $g.DrawLine($steep,1075,508,1154,508)
    Write-PlotText 'Плавный, tanh(400x)' 1173 489 24 $ink
    $g.DrawLine($step,1075,585,1154,585)
    Write-PlotText 'Скачок, sign(x)' 1173 566 24 $ink
    Write-PlotText 'x = задержка / 5000 мкс' 1070 646 22 $grey
    Write-PlotText '02    Какая связь со знаком осталась после учёта плавных зависимостей' 62 761 31 $ink 1
    Write-PlotText 'Вычли вклад линейной функции, tanh(40x) и их сочетаний. В таблице показано полное окно WhAM.' 64 816 23 $grey
    Write-PlotHeader 883 @('Источник','Остаток S102','Положительных','Остаток S99','Положительных','Порог пройден') @(265,592,797,995,1199,1400)
    $i=0
    foreach($a in @('step','smooth400','smooth40','P','J')){
        $label=@('Идеальный скачок','Плавный, tanh(400x)','Плавный, tanh(40x)','WhAM, проекция','Кодек, проекция')[$i]
        $y=944+60*$i
        $a1=Get-Value $all '102' 'all' $a
        $a2=Get-Value $all '99' 'all' $a
        $col=$ink
        if($i -eq 1){ $g.FillRectangle($orange,63,($y-6),1452,52);$col=$high }
        if($i -eq 3){ $g.FillRectangle($green,63,($y-6),1452,52);$col=$low }
        Write-PlotText $label 89 $y 24 $col 1
        Write-Cell (Format-Score $a1.residual) 592 $y 24 $col
        Write-Cell ($a1.wins+' из 24') 797 $y 24 $col
        Write-Cell (Format-Score $a2.residual) 995 $y 24 $col
        Write-Cell ($a2.wins+' из 24') 1199 $y 24 $col
        $answer=if($a1.flag -eq '1' -and $a2.flag -eq '1'){'Да'}else{'Нет'}
        Write-Cell $answer 1400 $y 24 $col 1
        $i++
    }
    Write-PlotText 'Нужны средний остаток ≥ 0,005 и положительный вклад хотя бы в 18 из 24 пар в каждом архиве.' 65 1261 22 $grey
    Write-PlotText 'Пять ближайших кадров дали те же решения. Идеальные кривые рассчитаны прямо из известных задержек.' 65 1301 22 $grey
    $g.FillRectangle($faint,63,1385,1452,143)
    Write-PlotText 'Критерий сработал и на скачке, и на резком непрерывном переходе.' 88 1408 28 $ink 1
    Write-PlotText 'У WhAM дополнительная связь со знаком не воспроизвелась. Реальные записи китов здесь не изучались.' 89 1464 23 $ink
    $bmp.Save((Join-Path $PSScriptRoot 's109-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$curve,$steep,$step)+@($fonts.Values)){$v.Dispose()}
}
