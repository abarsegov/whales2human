$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s107-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1580)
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





function Format-Percent([string]$n){ return (100*[double]$n).ToString('F1',$ru).Replace('-','−')+' %' }
function Get-Score([string]$arm,[string]$shift,[string]$panel) {
    $obj=@($rows|Where-Object {$_.arm -eq $arm -and $_.panel -eq $panel -and $_.k -eq $shift})
    if($obj.Length -ne 1){throw 'Expected a single summary row'}
    return $obj[0]
}
try{
    $g.Clear([System.Drawing.Color]::White)
    $rows=@(Get-DataTable 'summary'|Where-Object {$_.fold -eq 'all'})
    $stable=@(Get-DataTable 'stability'|Where-Object {$_.fold -eq 'all'})
    $delta=@(Get-DataTable 'contrasts'|Where-Object {$_.arm -eq 'H' -and ($_.baseline -eq 'B' -or $_.baseline -eq 'P')})
    if($delta.Length -ne 8){throw 'Missing paired comparison'}
    Write-PlotText 'ПЕЛЕНГ    /    WhAM    /    S107                                 СИНТЕТИЧЕСКИЕ ЗАПИСИ     •     31 ДЕКАБРЯ 2026' 62 31 22 $low 1
    Write-PlotText 'Сумма кадров немного снизила общую ошибку' 61 83 49 $ink 1
    Write-PlotText 'Для каждого пика взяли два средних вектора по соседним кадрам WhAM. К их разности добавили сумму.' 64 161 24 $grey
    Write-PlotText 'Линейную модель обучили на одном архиве и проверили на другом, при двух положениях каждой записи.' 64 201 24 $grey
    Write-PlotText '01    Изменилась ли ошибка при добавлении суммы?' 62 272 33 $ink 1
    Write-PlotText 'Медиана снижения средней абсолютной ошибки по наборам. Положительное значение означает улучшение.' 64 326 24 $grey
    Write-PlotHeader 383 @('Сравнение','Задержки','Сдвиг','Снижение ошибки','Интервал ≥95 %','Выигрыши') @(242,530,727,965,1210,1418)
    $i=0
    foreach($baseArm in @('B','P')){
        foreach($law in @('I','central')){
            foreach($k in @('0','3')){
                $v=$delta|Where-Object {$_.baseline -eq $baseArm -and $_.band -eq $law -and $_.k -eq $k}
                $y=444+53*$i
                $label=if($baseArm -eq 'B'){'С разностью'}else{'С подменой суммы'}
                $pop=if($law -eq 'I'){'Весь диапазон'}else{'В ±125 мкс'}
                $col=if($v.passed -eq '1'){$low}else{$ink}
                if(($i%4) -ge 2){$g.FillRectangle($faint,65,($y-6),1450,50)}
                Write-PlotText $label 79 $y 24 $ink
                Write-Cell $pop 530 $y 22 $grey
                Write-Cell ($([int]$k*10).ToString()+' мс') 727 $y 22 $grey
                Write-Cell (Format-Percent $v.fraction) 965 $y 24 $col 1
                $lbl=(100*[double]$v.lo).ToString('F1',$ru)+' … '+(100*[double]$v.hi).ToString('F1',$ru)
                Write-Cell ($lbl.Replace('-','−')+' %') 1210 $y 22 $col
                Write-Cell ($v.wins+' из '+$v.n) 1418 $y 23 $col 1
                $i++
            }
        }
    }
    Write-PlotText 'Весь диапазон — независимые задержки до 5 мс по модулю. Малые задержки собраны по всем четырём законам.' 65 885 21 $grey
    Write-PlotText 'При подмене сумму брали у другого события той же записи. Порог улучшения был задан заранее и равен 10 %.' 65 923 21 $grey
    Write-PlotText '02    Сколько малых задержек найдено с верным знаком' 62 995 33 $ink 1
    Write-PlotHeader 1058 @('Измерение','Без сдвига','Сдвиг 30 мс','В обоих положениях') @(268,684,968,1316)
    $arms=@('H','B','M','P','D','U')
    $names=@('WhAM, разность и сумма','WhAM, разность','WhAM, сумма','WhAM, с подменой суммы','Кодек, разность и сумма','Четыре полосы')
    for($j=0;$j -lt $arms.Length;$j++){
        $name=$arms[$j]
        $v=Get-Score $name '0' 'all'
        $u=Get-Score $name '3' 'all'
        $w=$stable|Where-Object {$_.arm -eq $name}
        if($w.central -ne '149'){throw 'Unexpected count'}
        $col=if($j -eq 5){$low}elseif($j -eq 0){$high}else{$slate}
        $y=1119+49*$j
        Write-PlotText $names[$j] 80 $y 23 $col 1
        Write-Cell ($v.signed_hit+' из 149') 684 $y 23 $col 1
        Write-Cell ($u.signed_hit+' из 149') 968 $y 23 $col 1
        $g.FillRectangle($faint,1152,($y+5),206,20)
        if([int]$w.both -gt 0){$g.FillRectangle($col,1152,($y+5),[Math]::Max(2,[int](206*[int]$w.both/149)),20)}
        Write-Cell $w.both 1433 $y 24 $col 1
    }
    $g.FillRectangle($faint,64,1435,1450,103)
    Write-PlotText 'Проверяется восстановление известной физической величины на синтетических записях.' 86 1449 23 $ink
    Write-PlotText 'Обнаружение дискретных единиц в записях кашалотов остаётся открытым вопросом.' 86 1490 23 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's107-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
