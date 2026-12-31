$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s93-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1520)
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




function Write-Pct($v){
    return (100*[double]$v).ToString('0.00',$ru)+'%'
}
$z=@(Get-DataTable 'summary' | Where-Object { $_.panel -eq 'P' })
$d=@(Get-DataTable 'draws' | Where-Object { $_.panel -eq 'P' })
if ($z.Count -ne 8 -or $d.Count -ne 192) {throw 'tables'}
$names=@('WhAM, пик WhAM','Кодек, пик WhAM','WhAM, пик энергии','Кодек, пик энергии','Четыре полосы','Ширина импульса','Фаза пика WhAM','Фаза пика энергии')
try {
    $g.Clear([Drawing.Color]::White)
    Write-PlotText 'ПЕЛЕНГ     /     WHAM     /     S93                                      31 ДЕКАБРЯ 2026     •     СИНТЕТИЧЕСКИЕ ЗАПИСИ S89' 78 44 23 $low 1

    Write-PlotText 'Можно ли по одному событию различить задержки?' 76 99 49 $ink 1
    Write-PlotText 'Изменения WhAM дают около 50% верных сравнений. По четырём полосам задержки различимы во всех повторах.' 79 178 24 $grey
    Write-PlotText '01    Доля пар, где меньшей задержке соответствует меньшее значение признака' 79 266 31 $ink 1
    $g.FillEllipse($low,86,337,19,19)
    Write-PlotText 'Одна и та же запись' 119 328 24 $low 1
    $g.FillRectangle($high,452,337,18,18)
    Write-PlotText 'Две разные записи' 486 328 24 $high 1
    Write-PlotText 'Среднее по 24 повторам, равенство даёт полбалла' 850 329 22 $grey
    $x0=420
    $scale=11.5
    foreach ($v in @(40,50,60,70,80,90,100)){
        $px=[int]($x0+($v-40)*$scale)
        $pen=if ($v -eq 50){$weak}else{$grid}
        $g.DrawLine($pen,$px,433,$px,884)
        Write-Cell "$v%" $px 392 21 $grey 1
    }
    Write-Cell 'Внутри' 1258 390 22 $low 1
    Write-Cell 'Между' 1436 390 22 $high 1
    for($j=0;$j -lt 8;$j++){
        $y=465+55*$j
        $a=[double]$z[$j].diagonal
        $b=[double]$z[$j].cross
        $xa=[int]($x0+($a*100-40)*$scale)
        $xb=[int]($x0+($b*100-40)*$scale)
        $bold=if($j -in @(0,4,5)){1}else{0}
        Write-PlotText $names[$j] 82 ($y-17) 23 $ink $bold
        $g.DrawLine($grid,415,$y,1115,$y)
        $g.DrawLine($strong,$xa,($y-7),$xb,($y+7))
        $g.FillEllipse($low,($xa-9),($y-16),18,18)
        $g.FillRectangle($high,($xb-8),($y-1),16,16)
        Write-Cell (Write-Pct $a) 1258 ($y-18) 24 $low $bold
        Write-Cell (Write-Pct $b) 1436 ($y-18) 24 $high $bold
    }
    Write-PlotText 'Пунктир обозначает случайный порядок. В каждой записи сигнал размещался в четырёх положениях.' 82 896 22 $grey
    $g.DrawLine($base,80,961,1497,961)
    Write-PlotText '02    В каких повторах порядок выдержал все 64 сочетания?' 79 1002 31 $ink 1
    $g.FillRectangle($low,87,1072,20,20)
    Write-PlotText 'Оба условия выполнены' 122 1065 22 $grey
    $g.FillRectangle($blue,475,1072,20,20)
    Write-PlotText 'Хотя бы одно условие нарушено' 510 1065 22 $grey
    Write-PlotText 'Для успеха нужно 20 из 24' 1140 1064 22 $ink 1
    $r=0
    foreach($i in @(0,5,4)){
        $y=1141+58*$r
        $part=@($d|Where-Object { $_.arm -eq $z[$i].arm }|Sort-Object {[int]$_.draw})
        Write-PlotText $names[$i] 81 $y 23 $ink 1
        for($j=0;$j -lt 24;$j++){
            $col=if([int]$part[$j].passed -eq 1){$low}else{$blue}
            $g.FillRectangle($col,(405+39*$j),($y+1),32,32)
        }
        Write-Cell ($z[$i].passed+' / 24') 1422 ($y-3) 27 $ink 1
        $r++
    }
    Write-PlotText 'В каждом сочетании требуется хотя бы 75% верных сравнений. Для 56 из 112 пар порядок должен быть верным всегда.' 81 1340 21 $grey
    Write-PlotText 'Две величины задержки заданы генератором. Проверка не устанавливает наличие классов у кашалотов.' 81 1414 23 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's93-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
