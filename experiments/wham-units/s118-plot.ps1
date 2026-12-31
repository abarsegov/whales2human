$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s118-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1550,1130)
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
    $main=Get-DataTable 'transfer'
    $stats=Get-DataTable 'contrasts'
    Write-PlotText 'ПЕЛЕНГ   /   WhAM     •     S118      /      СИНТЕТИЧЕСКИЕ ДАННЫЕ' 63 35 21 $low 1
    Write-PlotText 'Связь с величиной задержки воспроизвелась' 60 78 46 $ink 1
    Write-PlotText 'При всех 258 841 вариантах разбиения на 1–3 интервала в обеих нарезках сохраняется отрицательная связь.' 63 149 25 $grey
    Write-PlotText 'Показано наибольшее p для проекции WhAM. Порог для каждой серии равен 0,0125.' 63 184 25 $grey
    $names=@('Случайные знаки','Частая смена знака','Случайные знаки','Частая смена знака')
    $sub=@('I12   /   ориентир S117','G12   /   те же условия','I00   /   другие условия','G00   /   другие условия')
    for($j=0;$j -lt 4;$j++){
        $x=65+359*$j
        $bg=if($j -eq 0){$faint}else{$green}
        $g.FillRectangle($bg,$x,247,340,163)
        Write-PlotText $names[$j] ($x+16) 260 24 $ink 1
        Write-PlotText $sub[$j] ($x+16) 297 21 $grey
        $v=[double]$main[$j].H_max
        $q=[math]::Floor([math]::Log10($v))
        $mant=($v/[math]::Pow(10,$q)).ToString('0.00',$ru)
        $pow=@('⁰','¹','²','³','⁴','⁵','⁶','⁷','⁸','⁹')[[int](-$q)]
        Write-PlotText ("p = "+$mant+" × 10⁻"+$pow) ($x+16) 342 32 $low 1
    }
    Write-PlotText 'Устойчиво распознать чередование не удалось' 60 449 42 $ink 1
    Write-PlotText 'В скольких из 24 повторов показатель чередования у G ниже, чем у второго процесса, в обеих нарезках?' 63 515 25 $grey
    $a=@('H','U','Y','M')
    $arms=@('Проекция WhAM','Акустика, 4 полосы','Задержка со знаком','Модуль задержки')
    $test=@('GI','GC','GS')
    $heads=@('G и случайный I','G и плавный C','G и плавный S')
    for($col=0;$col -lt 3;$col++){
        $x=422+359*$col
        Write-PlotText $heads[$col] $x 582 24 $ink 1
        for($row=0;$row -lt 4;$row++){
            $y=639+67*$row
            if($col -eq 0){Write-PlotText $arms[$row] 64 ($y-5) 25 $ink 1}
            $r=$stats|Where-Object {$_.arm -eq $a[$row] -and $_.pair -eq $test[$col]}
            $count=[int]$r.negative
            $color=if([int]$r.flag -eq -1){$low}else{$slate}
            $g.FillRectangle($faint,$x,$y,240,29)
            if($count -gt 0){$g.FillRectangle($color,$x,$y,(10*$count),29)}
            Write-PlotText ([string]$count) ($x+252) ($y-5) 26 $color 1
        }
    }
    $g.FillRectangle($low,66,918,22,22)
    Write-PlotText 'Пройдены пороги по p и медиане' 100 910 24 $grey
    $g.FillRectangle($slate,595,918,22,22)
    Write-PlotText 'Хотя бы один порог не пройден' 629 910 24 $grey
    $g.FillRectangle($faint,64,978,1417,114)
    Write-PlotText 'WhAM различила G и C. Эту же разницу видно и по модулю задержки без знака.' 83 992 28 $ink 1
    Write-PlotText 'В двух других сравнениях критерий не выполнен. Вывод о дискретных единицах не подтверждён.' 84 1040 24 $ink
    $bmp.Save((Join-Path $PSScriptRoot 's118-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @($ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo)+@($fonts.Values)){$v.Dispose()}
}
