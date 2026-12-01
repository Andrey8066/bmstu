```plantuml
@startuml
actor User
participant "MainWindow" as MW
participant "OSMDataLoader" as ODL
participant "OSMDataParser" as ODP
participant "OSMClassifier" as OC
participant "RoadGraphBuilder" as RGB
participant "RoadClassifier" as RC
participant "RoadGraph" as RG
participant "OpenTopographyLoader" as OTL
participant "DEMReader" as DEM
participant "GLWidget" as GLW
participant "RoadGraphWindow" as RGW

== Загрузка данных OSM ==
User -> MW : открыть файл OSM
MW -> ODL : load(file)
ODL --> MW : raw OSM data
MW -> ODP : parse(rawData)
ODP -> OC : classify(feature)
OC --> ODP : OSMFeature\n(FeatureType, GeometryType)
ODP --> MW : features[]

== Загрузка рельефа ==
MW -> OTL : loadDEM(file)
OTL -> DEM : read(file)
DEM --> OTL : elevation data
OTL --> MW : DEM data
MW -> GLW : setDEM(demData)

== Построение графа дорог ==
MW -> RGB : build(features)
RGB -> RC : classifyRoad(feature)
RC --> RGB : RoadCategory
RGB -> RG : addNode/addEdge(...)
RGB --> MW : RoadGraph
MW -> GLW : setGraph(graph)

== Отображение ==
MW -> RGW : show(graph)
RGW -> RG : getNodes()/getEdges()
RG --> RGW : graph data
RGW --> User : визуализация графа

@enduml
```