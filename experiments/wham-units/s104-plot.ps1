$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s104-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1450)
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





function Format-Decimal([double]$n){return $n.ToString("F3",$ru).Replace('-','−')}
function Write-Score([int]$x,[int]$y,[double]$n,$col){
    $g.FillRectangle($faint,$x,($y+6),385,21)
    $g.FillRectangle($col,$x,($y+6),[int](385*$n),21)
    Write-Cell (Format-Decimal $n) ($x+450) $y 24 $col 1
}
try{
    $g.Clear([System.Drawing.Color]::White)
    $summary=Get-DataTable 'summary'
    $joint=Get-DataTable 'matched'
    $s=@($summary|Where-Object { $_.arm -eq 'H' -and $_.panel -eq 'I' })
    if($s.Length -ne 4 -or $joint.Length -ne 32){ throw 'Incomplete results' }
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S104                             СИНТЕТИЧЕСКИЕ ЗАПИСИ     •     31 ДЕКАБРЯ 2026' 62 31 22 $low 1
    Write-PlotText 'Устойчивый признак почти не отражал задержку' 60 84 49 $ink 1
    Write-PlotText 'Одни и те же импульсы смещали относительно сетки модели. Выбирали один признак слоя 10,' 64 165 26 $grey
    Write-PlotText 'который лучше всего воспроизводился при сдвиге. Для проверки брали другие записи.' 64 205 26 $grey
    Write-PlotText '01    Независимые задержки импульсов' 62 278 33 $ink 1
    Write-PlotText 'Сравнение для WhAM. В каждом столбце медиана по 24 записям, шкала от 0 до 1.' 64 334 24 $grey
    Write-PlotHeader 395 @('Архив и часть','Согласие между сдвигами','Связь с истинной задержкой, |r|') @(190,650,1237)
    for($i=0;$i -lt 4;$i++){
        $v=$s[$i]
        $y=462+56*$i
        Write-Cell ('S'+$v.bank+'   /   '+$v.fold) 190 $y 25 $ink 1
        Write-Score 396 $y $v.single $low
        Write-Score 988 $y $v.rho $high
    }
    Write-PlotText 'Для каждой записи брали наименьшее согласие среди пар сдвигов и наименьшую |r| среди сдвигов.' 63 697 22 $grey
    Write-PlotText '02    Что осталось после вычитания общей части' 62 767 33 $ink 1
    Write-PlotText 'В четырёх вариантах записи совпадали время событий, несущие и фон. Менялся закон задержек.' 64 822 24 $grey
    Write-PlotText 'Доля энергии ниже показывает, сколько вариации признака осталось после вычитания.' 64 858 24 $grey
    Write-PlotHeader 922 @('Признак','Остаток энергии','Согласие','Связь с задержкой, |r|','Прошли') @(239,562,829,1132,1418)
    $names=@('WhAM, слой 10','WhAM, ось S103','Кодек','Четыре полосы','Интервал')
    $arms=@('H','P','D','U','T')
    for($i=0;$i -lt 5;$i++){
        $y=982+$i*53
        $items=@($joint|Where-Object { $_.arm -eq $arms[$i] })
        $col=if($i -eq 0){$high}elseif($i -eq 3){$low}else{$ink}
        Write-PlotText $names[$i] 86 $y 25 $col 1
        for($j=0;$j -lt 3;$j++){
            $k=@('fraction','concordance','correlation')[$j]
            $vals=@($items|ForEach-Object { [double]$_.$k }|Sort-Object)
            if($j -eq 0){
                $lbl=(100*$vals[0]).ToString('F2',$ru)+'–'+(100*$vals[3]).ToString('F2',$ru)+' %'
                if($vals[3] -lt .0001){$lbl='< 0,01 %'}
            }else{
                $lo=Format-Decimal $vals[0]
                $hi=Format-Decimal $vals[3]
                $lbl=if($lo -eq $hi){$lo}else{$lo+' … '+$hi}
            }
            Write-Cell $lbl @(562,829,1132)[$j] $y 24 $col
        }
        $counts=@($items|ForEach-Object {$_.success}|Sort-Object -Unique)
        if($counts.Length -ne 1){ throw 'Report each fold separately' }
        Write-Cell ($counts[0]+' из 24') 1418 $y 25 $col 1
    }
    $g.FillRectangle($faint,64,1268,1450,129)
    Write-PlotText 'Показан разброс четырёх медиан. Число успехов одинаково в каждой части обоих архивов.' 82 1282 23 $ink
    Write-PlotText 'Для успеха нужны доля энергии ≥ 25 %, согласие ≥ 0,80 и |r| ≥ 0,70 при едином знаке связи.' 82 1324 23 $ink
    Write-PlotText 'Здесь проверяется задержка. Наличие дискретных единиц по этим данным не установлено.' 82 1365 22 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's104-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
