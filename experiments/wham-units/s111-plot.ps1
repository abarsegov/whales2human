$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s111-'+$name+'.csv'))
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





function Get-Row($table,$a,$b){
    $row=@($table|Where-Object { $_.arm -eq $a -and $_.band -eq $b })
    if($row.Length -ne 1){throw 'Not one row'}
    return $row[0]
}
function Get-Percent($number){
    return (([double]$number)*100).ToString('F1',$ru)+' %'
}
function Get-Number($number){
    return ([double]$number).ToString('N0',$ru)
}
function Write-Rate($number,$x,$y,$brush){
    $g.FillRectangle($faint,$x,($y+9),161,15)
    $w=[int]([double]$number*161)
    if($w -gt 0){$g.FillRectangle($brush,$x,($y+9),$w,15)}
    Write-Cell (Get-Percent $number) ($x+226) $y 23 $ink 1
}
try{
    $g.Clear([System.Drawing.Color]::White)
    $all=Get-DataTable 'contrasts'
    $pieces=Get-DataTable 'parts'
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S111                                  СИНТЕТИЧЕСКИЕ ЗАПИСИ    •    31 ДЕКАБРЯ 2026' 62 32 22 $low 1
    Write-PlotText 'WhAM различает большие перепады задержки' 61 85 49 $ink 1
    Write-PlotText 'При разнице более 1 мс модель обычно верно определяет, какая задержка больше.' 64 167 25 $grey
    Write-PlotText 'Величина этой разницы редко воспроизводится с заданной точностью.' 64 207 25 $grey
    Write-PlotText '01    Сравнили варианты события при одном и том же фоне' 62 284 32 $ink 1
    Write-PlotText 'Правильное направление и точность должны сохраняться при обоих положениях окна с шагом 30 мс.' 64 336 23 $grey
    Write-PlotHeader 399 @('Источник','Верный порядок','Порядок и точность','Ошибка¹, мкс') @(266,691,1058,1375)
    foreach($band in @('broad','near')){
        $y=if($band -eq 'broad'){463}else{730}
        $title=if($band -eq 'broad'){'Разница более 1000 мкс     /     7053 сравнения     /     допуск 500 мкс'}else{'Разница до 250 мкс     /     415 сравнений     /     допуск 125 мкс'}
        Write-PlotText $title 75 $y 24 $slate 1
        $i=0
        foreach($a in @('H','D','U')){
            $row=Get-Row $all $a $band
            $label=@('WhAM, блок 10','Кодек','Акустика, четыре полосы')[$i]
            $v=$y+55+$i*61
            $bold=if($i -eq 0){1}else{0}
            Write-PlotText $label 84 $v 24 $ink $bold
            Write-Rate $row.rate_both 551 $v $low
            Write-Rate $row.precise_rate 922 $v $slate
            Write-Cell (Get-Number $row.worst_median) 1375 $v 24 $ink $bold
            $i++
        }
    }
    Write-PlotText '¹ Для каждой пары взята большая из двух абсолютных ошибок в разнице задержек. Показана медиана.' 65 1004 21 $grey
    Write-PlotText '02    Какая часть ошибки WhAM связана со сдвигом окна' 62 1085 31 $ink 1
    Write-PlotText 'Доли в сумме квадратов ошибок. Учитываются все четыре варианта события и оба положения окна.' 64 1134 23 $grey
    $h=@($pieces | Where-Object {$_.arm -eq 'H'})[0]
    $x=68
    $i=0
    foreach($key in @('shared_share','law_share','shift_share','interaction_share')){
        $v=[double]$h.$key
        $w=[int](1440*$v)
        $bg=@($blue,$green,$orange,$soft)[$i]
        $label=@('Общая часть','Различия вариантов','Сдвиг окна','Их взаимодействие')[$i]
        $g.FillRectangle($bg,$x,1202,($w-3),104)
        Write-Cell (Get-Percent $v) ($x+$w/2) 1214 29 $ink 1
        Write-Cell $label ($x+$w/2) 1260 21 $ink
        $x+=$w
        $i++
    }
    Write-PlotText 'Усреднение двух положений убрало 32,7 % суммы квадратов ошибок. Среднеквадратичная ошибка' 65 1342 23 $grey
    Write-PlotText 'снизилась с 1503 до 1233 мкс. Сдвиг окна остаётся лишь одной из причин неточности.' 65 1380 23 $grey
    $g.FillRectangle($faint,63,1459,1452,82)
    Write-PlotText 'Синтетический архив S99. Изменения соседних событий тоже могут влиять на отклик модели.' 88 1481 24 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's111-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
