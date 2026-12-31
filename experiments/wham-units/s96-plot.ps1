$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s96-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1550)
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





$t=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 's96-gates.json') | ConvertFrom-Json
$z=@(Get-DataTable 'draws'| Where-Object { $_.view -eq 'Pooled' -and $_.panel -eq 'R' })
$latent=@(Get-DataTable 'latent' | Where-Object {$_.panel -eq 'R'} | Sort-Object @{Expression={[int]$_.bridges}},@{Expression={[int]$_.draw}})
if($z.Count -ne 144 -or $latent.Count -ne 24){throw 'tables'}
$names=@('WhAM, пик WhAM','Кодек, пик WhAM','WhAM, пик энергии','Кодек, пик энергии','Четыре полосы','Интервал между пиками','Задержки генератора')
$codes=@('H','D','J','K','U','T','L')
try {
    $g.Clear([Drawing.Color]::White)
    Write-PlotText 'ПЕЛЕНГ     /     WHAM     /     S96                                        31 ДЕКАБРЯ 2026     •     СИНТЕТИЧЕСКИЙ ТЕСТ' 78 45 22 $low 1
    Write-PlotText 'Когда разрыв повторяется в другой записи?' 76 102 51 $ink 1
    Write-PlotText 'В каждом повторе две независимые записи по 30 событий. Граница должна переноситься в обоих направлениях.' 79 181 23 $grey
    Write-PlotText '01    Как часто метод различал два источника в 24 повторах' 79 259 32 $ink 1
    $g.FillRectangle($low,85,339,21,21)
    Write-PlotText 'Верно восстановил две группы' 121 330 23 $ink 1
    $g.FillRectangle($high,697,339,21,21)
    Write-PlotText 'Ошибочно разделил непрерывный сигнал' 734 330 23 $ink 1
    $g.FillRectangle($faint,78,389,1427,56)
    Write-PlotText 'Признак' 96 403 22 $grey 1
    Write-Cell 'Две группы' 570 402 22 $low 1
    Write-Cell '5% в промежутке' 935 402 22 $high 1
    Write-Cell 'Равномерно' 1237 402 22 $high 1
    Write-Cell 'Шум' 1422 402 22 $high 1
    for($j=0;$j -lt $codes.Count;$j++){
        $key=$codes[$j]
        if($j -lt 6){
            $v=$t.arms.$key
            $vals=@($v.recovery,$v.calls[1],$v.calls[2],$v.calls[3])
        }else{
            $vals=@($t.latent.G.success,$t.latent.R.success,$t.latent.F.success,'—')
        }
        $y=469+58*$j
        $bold=if($j -in @(0,4,6)){1}else{0}
        if($j -eq 6){$g.DrawLine($base,86,($y-14),1496,($y-14))}
        Write-PlotText $names[$j] 91 $y 23 $ink $bold
        for($c=0;$c -lt 2;$c++){
            $x=450+365*$c
            $col=if($c){$high}else{$low}
            $num=[int]$vals[$c]
            $g.FillRectangle($faint,$x,($y+9),216,16)
            if($num){$g.FillRectangle($col,$x,($y+9),(9*$num),16)}
            Write-Cell ([string]$num) ($x+257) ($y-2) 25 $col 1
        }
        Write-Cell ([string]$vals[2]) 1237 ($y-2) 25 $ink $bold
        Write-Cell ([string]$vals[3]) 1422 ($y-2) 25 $ink $bold
    }
    Write-PlotText 'Для успеха нужно восстановить группы минимум 20 раз и ошибиться не более раза на каждом из трёх контролей.' 80 895 22 $grey
    $g.DrawLine($base,80,959,1498,959)
    Write-PlotText '02    В 8 из 9 ложных разрывов между группами были события' 79 1006 31 $ink 1
    Write-PlotText 'Столбец — один повтор с непрерывным источником. Оранжевый цвет отмечает ложный вывод о разрыве.' 80 1067 21 $grey
    $lbl=@('Событий в промежутке','WhAM, пик WhAM','Четыре полосы','Задержки генератора')
    for($r=0;$r -lt 4;$r++){Write-PlotText $lbl[$r] 92 (1145+57*$r) 22 $ink 1}
    for($i=0;$i -lt 24;$i++){
        $item=$latent[$i]
        $x=411+45*$i
        Write-Cell $item.bridges ($x+18) 1142 23 $ink 1
        foreach($r in @(1,2,3)){
            if($r -eq 3){$flag=[int]$item.call}
            else{
                $arm=if($r -eq 1){'H'}else{'U'}
                $m=@($z|Where-Object {$_.arm -eq $arm -and $_.draw -eq $item.draw})
                if($m.Count -ne 1){throw 'row'}
                $flag=[int]$m[0].call
            }
            $col=if ($flag){$high}else{$blue}
            $g.FillRectangle($col,$x,(1143+57*$r),36,33)
        }
    }
    Write-PlotText 'В последней строке то же правило получает точные задержки без ошибок детектора или измерения.' 82 1413 22 $grey
    Write-PlotText 'Контроль на синтетике не устанавливает, есть ли дискретные единицы в сигналах кашалотов.' 81 1475 23 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's96-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
