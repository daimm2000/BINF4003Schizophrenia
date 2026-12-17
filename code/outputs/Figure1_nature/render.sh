sed '/^func down/,$d;s/233D4D/20272B/' ../Figure1/draw.swift >draw.swift
cat layout tree.swiftpart tailpart >>draw.swift
sed -n '/^let data=/,$p' ../Figure1/draw.swift >>draw.swift
swift -module-cache-path /tmp/fig1schzcache draw.swift
