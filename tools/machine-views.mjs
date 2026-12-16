// Resolve against the names in the delivered SolidCraft file. Selection changes
// visibility and framing only. Moving parts retain all upstream transforms.
export function inspectionViews(id,group,doc) {
  const names = [...new Set(doc.features.flatMap(f=>f.body_names || []))]
  const views = {}
  function add(label,pattern) {
    const parts = names.filter(n=>pattern.test(n))
    if (parts.length>1) views[label] = parts
  }
  if (id==='wire-edm' || id==='edm-wire-feed') {
    add('Brake',/^Brake /)
    add('Pay-off',/^(Supply |Entry |Inlet wire)/)
    add('Wire path',/^(Supply |Entry |Inlet wire|Rising strand|Cutting strand|Winding strand|Take-up |Brake |(Upper|Lower) (wire die|guide block|carbide pickup|contact screw))/)
    add('Take-up',/^Take-up /)
    add('Wire guides',/^(Cutting strand|(Upper|Lower) (wire die|guide |carbide pickup|contact screw))/)
    add('Lower gantry',/^(XY |[CD] |Bottom |Lower tool plate|Lower saddle screw)/)
    add('Upper gantry',/^(UV |[AB] |Top |Upper tool plate|Upper saddle screw)/)
    add('Workholding',/vise|fixture fixing|window fixture|cutting strand/i)
    add('Water circuit',/water|immersion tank|waste downpipe|pump|intake|settling|reservoir|conductivity|level |impeller|drain |pressure|filter|particle |resin |jet |tee|metering/i)
    add('Filtration',/particle |resin |pressure|filter|metering|clean tee|pump discharge/i)
    add('Pump',/^Pump (casing|motor)|Intake screen|Flush impeller/)
  } else if (group.endsWith('/edm')) {
    add('Straightening',/^[XY] (roll |straightener)/)
    add('Tension',/^(Load |Dancer |(Up|Down) (fixed strand|fairlead)|Fairlead bridge)/)
    add('Wire guides',/^(Upper|Lower) (die|diamond|guide|flush|carbide|contact|X trim|Y trim)/)
    add('Die seat',/^Upper (diamond guide|guide sleeve|die retainer)$/)
    add('Upper contact',/^Upper (die retainer|diamond|guide|flush|carbide|contact)/)
    add('Wire pickup',/^(Capstan|Pinch|Nip|Pull )/)
    add('Water circuit',/pump|intake|settling|reservoir|conductivity|level |impeller|waste |drain |pressure|filter|particle |resin |jet |tee|metering|flush head|flow trim/i)
    add('Filtration',/particle |resin |pressure|filter|metering|clean tee|pump discharge/i)
    add('Pump',/^Pump (casing|motor)|Intake screen|Flush impeller/)
  } else if (group.endsWith('/mills') || id==='mill-sfu1605-stage') {
    add('Fixed bearing',/^(X|Table) (BK|7001|M12 fine)/)
    add('Free bearing',/^(X|Table) (BF|6000|C10)/)
    add('Screw and nut',/^(X|Table) (SFNU|Rolled screw|Nut carrier|Index|BK|BF|6000|7001|C10|M12)/)
    add('Spindle',/clamping neck|front bearing|fan casing|windings|rear cap|^rotor|impeller|^nut$|collet|cutter|split neck|pickup elbow/i)
    add('Chip collection',/collection drum|PET cartridge|extractor head|extraction wheel/i)
  }
  if (group.endsWith('/fixtures') || group.endsWith('/mills')) {
    add('Chuck and drive',/chuck|backplate|pulley|timing belt|quill|live point|^nose |^jaw /i)
    if (id==='cnc-mill-5' || id==='mill-ac-trunnion')
      add('Tilting table',/upright|fixture base|cradle|trunnion|^[AC] |outboard|journal|flanged blank/i)
  }
  if (group.endsWith('printers')) {
    add('Filament supply',/reel|spool|winding|wound filament|filament guide|^retaining cap|608 |runout|SFS|roof guide|axle sleeve/i)
    add('Print head',/hob|extrud|nozzle|heater$|heat break|^fin |hotend|heatsink|BLTouch|part fan|cooling|Hemera|^drive housing/i)
    add('Z lift',/^Port (T8|thrust|lift|leadscrew|bearing|shaft|housing washer|coupling|nut|626|floating|stepper|index)/)
    add('Heated bed',/^bed |heated bed|heater plate|sheet|silicone|leveling post/i)
    add('Exhaust',/exhaust|fan screw/i)
  }
  if (group.endsWith('/lasers')) {
    add('Extraction',/filter chamber|capture lip|underbed|^(inlet|outlet) flange|extraction port|cassette|service lid|lid grip|collector shelf/i)
    add('Service bay',/service bay|controls fan|cabinet outlet|coolant/i)
    add('Cross slide',/^Cross /)
    add('Head mounting',/^Head |Fan housing|collar|Tool tip|Upper cartridge|Service union|Process monitor/)
  }
  return views
}
