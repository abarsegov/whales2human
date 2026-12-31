$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$ru=[Globalization.CultureInfo]::GetCultureInfo('ru-RU')
function Get-DataTable([string]$name){
    return Import-Csv -LiteralPath (Join-Path $PSScriptRoot ('s137-'+$name+'.csv'))
}
$bmp=[System.Drawing.Bitmap]::new(1580,1350)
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
function Format-Rate([double]$x){return ($x*100).ToString('0.0',$ru)+' %'}
function Format-Tail([double]$v){return $v.ToString('0.00000',$ru)}

function Read-Percent([double]$rate){return ($rate*100).ToString('0.00',$ru)+' %'}
$neutral=New-PlotBrush '#94A8B7'
function Get-Fraction([string]$value){
    $pair=$value.Split('/')
    if($pair.Length -eq 1){return [double]$pair[0]}
    return [double]$pair[0]/[double]$pair[1]
}
$white=New-PlotBrush '#FFFFFF'
function Format-Difference([double]$delta){return (100*$delta).ToString('+0.00;-0.00;0.00',$ru)+' п. п.'}
function Format-Value([double]$number){
    return $number.ToString('+0.0000;-0.0000;0.0000',$ru)
}
try{
    $g.Clear([Drawing.Color]::White)
    $table=@(Get-DataTable 'summary')
    $sites=@(Get-DataTable 'positions' | Where-Object { $_.method -eq 'H' })
    if($table.Count -ne 12 -or $sites.Count -ne 72){throw 'Missing records'}
    Write-PlotText 'ПЕЛЕНГ     /     S137      •      СИНТЕТИЧЕСКИЕ СИГНАЛЫ      /      12 ОТЛОЖЕННЫХ СЕРИЙ' 52 28 21 $low 1
    Write-PlotText 'Один изменённый импульс и два неизменных соседа' 48 69 48 $ink 1
    Write-PlotText 'В каждой паре записей обменяли задержку одного импульса. Для каждой замены взяли исходный сигнал заново.' 52 148 25 $grey
    Write-PlotText 'Зачёт, если сходство с донором относительно исходной записи выросло и сдвиг больше, чем в среднем у соседей.' 52 186 25 $grey
    $g.DrawLine($base,52,248,1520,248)
    Write-PlotText 'WhAM    /    36 замен в каждой группе' 52 269 30 $ink 1
    $g.FillRectangle($low,815,276,23,23)
    Write-PlotText 'зачёт' 846 270 23 $ink
    $g.FillRectangle($orange,965,276,23,23)
    Write-PlotText 'без зачёта' 998 270 23 $ink
    Write-PlotText 'Число в ячейке — позиция' 1210 270 22 $grey
    $panels=@('I','B')
    $titles=@('I    Равномерные задержки','B    Баланс по диапазонам')
    for($p=0;$p -lt 2;$p++){
        $panel=$panels[$p]
        $x=53+754*$p
        $h=$table | Where-Object { $_.panel -eq $panel -and $_.method -eq 'H' }
        Write-PlotText $titles[$p] $x 337 25 $ink 1
        Write-Cell ($h.hits+' / 36') ($x+625) 328 34 $low 1
        Write-PlotText 'Серия' $x 392 20 $grey
        for($i=0;$i -lt 12;$i++){
            Write-Cell ([string]($i+12)) ($x+143+47*$i) 393 20 $grey
        }
        $rows=@('Начало','Середина','Конец')
        foreach($s in 0..2){
            Write-PlotText $rows[$s] $x (441+52*$s) 21 $grey
        }
        foreach($row in ($sites | Where-Object {$_.panel -eq $panel})){
            $cx=$x+143+47*([int]$row.draw-12)
            $cy=430+52*[int]$row.stratum
            $color=$orange
            $type=$ink
            if($row.hits -eq '1'){ $color=$low; $type=$white }
            $g.FillRectangle($color,($cx-21),$cy,42,46)
            Write-Cell ([string][int]$row.site) $cx ($cy+9) 21 $type 1
        }
        Write-PlotText ('Смена выбора в пользу донора — '+$h.reversals+' из 144 сравнений') $x 603 21 $ink
    }
    Write-PlotText 'Позиции с нуля. На каждую замену приходятся две записи и два положения окна. Все четыре сравнения усреднены до зачёта.' 52 653 21 $grey
    $g.DrawLine($base,52,707,1520,707)
    Write-PlotText 'Сколько замен получили зачёт' 52 730 31 $ink 1
    Write-PlotText 'Пунктир — минимум для WhAM по статистическому критерию (27 из 36)' 650 737 23 $grey
    Write-PlotText 'Способ сравнения' 52 800 22 $grey 1
    for($p=0;$p -lt 2;$p++){
        $x=429+$p*556
        Write-PlotText $titles[$p] $x 796 23 $ink 1
        Write-Cell 'Сдвиг' ($x+355) 796 21 $grey
        Write-Cell 'Соседи' ($x+463) 796 21 $grey
    }
    $methods=@('H','C','D','U','R','T')
    $labels=@('WhAM, сравнение по парам','WhAM напрямую','Кодек','Акустика, 4 полосы','Перемешанные пары','Время события')
    for($i=0;$i -lt 6;$i++){
        $y=843+52*$i
        $m=$methods[$i]
        if($i -eq 0){ $g.FillRectangle($faint,50,($y-5),1470,48) }
        Write-PlotText ($m+'   '+$labels[$i]) 54 $y 23 $ink ([int]($i -eq 0))
        for($p=0;$p -lt 2;$p++){
            $x=429+$p*556
            $r=$table | Where-Object { $_.method -eq $m -and $_.panel -eq $panels[$p] }
            $color=$slate
            if($m -eq 'H'){$color=$low}
            if($m -eq 'U'){$color=$purple}
            $g.FillRectangle($blue,$x,($y+7),216,19)
            $g.FillRectangle($color,$x,($y+7),(6*[int]$r.hits),19)
            $g.DrawLine($goal,($x+162),($y+1),($x+162),($y+32))
            Write-Cell $r.hits ($x+255) ($y-2) 25 $ink 1
            Write-Cell (Format-Value $r.delta) ($x+355) $y 21 $ink
            Write-Cell (Format-Value $r.neighbors) ($x+463) $y 21 $grey
        }
    }
    $g.DrawLine($base,52,1171,1520,1171)
    Write-PlotText 'Сдвиг — половина изменения разницы в сходстве с донором и с исходной записью. У T единица измерения — секунда.' 52 1195 22 $grey
    Write-PlotText 'WhAM заморожена. Сравнение H обучено на порядке пиков. Зачёт не требует, чтобы донор стал предпочтительнее.' 52 1235 22 $grey
    Write-PlotText 'Такую реакцию может дать непрерывная задержка. Дискретность единиц и перенос на записи кашалотов не проверены.' 52 1281 23 $ink 1
    $bmp.Save((Join-Path $PSScriptRoot 's137-figure.png'),[Drawing.Imaging.ImageFormat]::Png)
}
finally{
    $g.Dispose()
    $bmp.Dispose()
    foreach($v in @( $white,$ink,$grey,$low,$high,$faint,$grid,$base,$strong,$weak,$green,$soft,$blue,$orange,$slate,$purple,$goal,$halo,$neutral)+@($fonts.Values)){$v.Dispose()}
}
