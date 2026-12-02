```plantuml

@startuml
hide empty members
skinparam classAttributeIconSize 0
skinparam packageStyle rectangle
skinparam linetype ortho
skinparam shadowing false

' ==================================================
' ИНТЕРФЕЙС ПОЛЬЗОВАТЕЛЯ
' ==================================================

package "Пользовательский интерфейс" {

    class MainWindow {
        - latitudeInput: QDoubleSpinBox*
        - longitudeInput: QDoubleSpinBox*
        - radiusInput: QDoubleSpinBox*
        - timeoutInput: QDoubleSpinBox*
        - loadButton: QPushButton*
        - buildGraphButton: QPushButton*
        - glWidget: GLWidget*
        - loader: OSMDataLoader*
        - demLoader: OpenTopographyLoader*
        - osmFeatures: QVector<OSMFeature>
        - classifiedRoads: QVector<ClassifiedRoad>
        - selectedCategories: QSet<int>
        - roadGraph: RoadGraph
        + MainWindow(parent: QWidget*)
        - onLoadButtonClicked(): void
        - onLoadOsmJsonButtonClicked(): void
        - onSaveProjectButtonClicked(): void
        - onOpenProjectButtonClicked(): void
        - onDemButtonClicked(): void
        - onRoadCategoryChanged(): void
        - onBuildGraphClicked(): void
        - demLoaderFinished(fileName: QString): void
        - loadOSMFeatures(elements: QJsonArray): void
        - setupRoadMenu(): void
        - updateRoadMenuText(): void
        - updateRoadHighlight(): void
    }

    class GLWidget {
        - shaderProgram: QOpenGLShaderProgram
        - vertexBuffer: QOpenGLBuffer
        - featureBuffer: QOpenGLBuffer
        - vertices: vector<Vertex>
        - featureVertices: vector<Vertex>
        - dem: DEMData
        - features: QVector<OSMFeature>
        - meshReady: bool
        - shaderReady: bool
        - rotationX: float
        - rotationZ: float
        - zoom: float
        - panX: float
        - panY: float
        - verticalScaleCoefficient: float
        - highlightedFeatureIds: QSet<qint64>
        + GLWidget(parent: QWidget*)
        + ~GLWidget()
        + setDEM(data: DEMData): void
        + setFeatures(features: QVector<OSMFeature>): void
        + getDEM(): DEMData&
        + getFeatures(): QVector<OSMFeature>&
        + getVerticalScale(): float
        + setVerticalScale(value: float): void
        + setHighlightedFeatures(ids: QSet<qint64>): void
        + addBuildingFeature(feature: OSMFeature): void
        + addRoadFeature(feature: OSMFeature): void
        + addRoadAreaFeature(feature: OSMFeature): void
        + addWaterAreaFeature(feature: OSMFeature): void
        + addWaterLineFeature(feature: OSMFeature): void
        + addVegetationAreaFeature(feature: OSMFeature): void
        + addVegetationPointFeature(feature: OSMFeature): void
        + addLanduseAreaFeature(feature: OSMFeature): void
        + addRailwayFeature(feature: OSMFeature): void
        + addAmenityPointFeature(feature: OSMFeature): void
        + addAmenityAreaFeature(feature: OSMFeature): void
        # initializeGL(): void
        # resizeGL(width: int, height: int): void
        # paintGL(): void
        # mousePressEvent(event: QMouseEvent*): void
        # mouseMoveEvent(event: QMouseEvent*): void
        # wheelEvent(event: QWheelEvent*): void
        - rebuildMesh(): void
        - rebuildFeatureMesh(): void
        - geoToScene(point: GeoPoint, result: ScenePoint): bool
        - sampleElevation(x: double, y: double, elevation: float): bool
        - appendBuilding(feature: OSMFeature): void
        - appendPolygon(feature: OSMFeature): void
        - appendLine(feature: OSMFeature, width: float, offset: float): void
        - appendPoint(feature: OSMFeature, size: float): void
        - uploadTerrainBuffer(): void
        - uploadFeatureBuffer(): void
    }

    class RoadGraphWindow {
        - scene: QGraphicsScene*
        - view: QGraphicsView*
        - dragging: bool
        - lastMousePosition: QPoint
        + RoadGraphWindow(graph: RoadGraph, parent: QWidget*)
        # eventFilter(watched: QObject*, event: QEvent*): bool
        - drawGraph(graph: RoadGraph): void
    }

    class FeatureDispatcher {
        - m_widget: GLWidget*
        + FeatureDispatcher(widget: GLWidget*)
        + dispatch(feature: OSMFeature): void
        + dispatchAll(features: QVector<OSMFeature>): void
        - dispatchBuilding(feature: OSMFeature): void
        - dispatchRoad(feature: OSMFeature): void
        - dispatchWater(feature: OSMFeature): void
        - dispatchVegetation(feature: OSMFeature): void
        - dispatchLanduse(feature: OSMFeature): void
        - dispatchRailway(feature: OSMFeature): void
        - dispatchAmenity(feature: OSMFeature): void
    }
}

' ==================================================
' ЗАГРУЗКА И ОБРАБОТКА ДАННЫХ
' ==================================================

package "Загрузка данных" {

    class OSMDataLoader {
        + filePath: QString
        - servers: QStringList
        - activeQuery: QString
        - activeQueryType: QString
        - requestAttempt: int
        - maxAttempts: int
        - manager: QNetworkAccessManager*
        - defaultArea: OSMDataLoaderArea
        - requestResult: QByteArray
        - reply: QNetworkReply*
        - url: QUrl
        - timeout: int
        + OSMDataLoader(apiUrl: QString, lat: double, lon: double, radius: double)
        + fetchOSMData(queryType: QString, timeout: int, area: QRect): QByteArray
        + getDefaultArea(): OSMDataLoaderArea
        + setArea(area: OSMDataLoaderArea): void
        + setArea(lat: double, lon: double, radius: double): void
        + waitData(): void
        + buildOverpassQuery(timeout: int, queryType: QString): QString
        + saveToJSONFile(data: QJsonArray, filename: QString): QString
        - sendNextRequest(): void
        - radToLat(radius: double): double
        - radToLon(radius: double): double
        + dataLoaded(rawJSON: QJsonArray, queryType: QString)
        + errorOccurred(errorMessage: QString)
    }

    class OpenTopographyLoader {
        - manager: QNetworkAccessManager*
        + OpenTopographyLoader(parent: QObject*)
        + downloadDEM(south: double, north: double, west: double, east: double, outputFile: QString): void
        - isGeoTiff(data: QByteArray): bool
        + downloadFinished(fileName: QString)
        + downloadError(message: QString)
        + downloadProgress(received: qint64, total: qint64)
    }

    class DEMReader {
        + {static} loadDem(fileName: QString, out: DEMData): bool
    }

    class OSMDataParser {
        + {static} parse(elements: QJsonArray): QVector<OSMFeature>
    }

    class OSMClassifier {
        + {static} classify(tags: QJsonObject): OSMFeatureType
    }
}

' ==================================================
' МОДЕЛЬ ДАННЫХ OSM
' ==================================================

package "Модель данных OSM" {

    class OSMFeature {
        - id: qint64
        - type: OSMFeatureType
        - geometryType: OSMGeometryType
        - geometry: QVector<GeoPoint>
        - innerRings: QVector<QVector<GeoPoint>>
        - tags: QJsonObject
        - heightMeters: float
        - minHeightMeters: float
        - widthMeters: float
        - colors: Colors
        + getId(): qint64
        + setId(value: qint64): void
        + getType(): OSMFeatureType
        + setType(value: OSMFeatureType): void
        + addType(value: OSMFeatureType): void
        + hasType(flag: OSMFeatureType): bool
        + getGeometryType(): OSMGeometryType
        + setGeometryType(value: OSMGeometryType): void
        + getGeometry(): QVector<GeoPoint>&
        + setGeometry(value: QVector<GeoPoint>): void
        + getInnerRings(): QVector<QVector<GeoPoint>>&
        + setInnerRings(value: QVector<QVector<GeoPoint>>): void
        + getTags(): QJsonObject
        + getTag(tagName: QString): QString
        + setTags(value: QJsonObject): void
        + getHeightMeters(): float
        + setHeightMeters(value: float): void
        + getMinHeightMeters(): float
        + setMinHeightMeters(value: float): void
        + getWidthMeters(): float
        + setWidthMeters(value: float): void
        + getColors(): Colors
        + setColors(value: Colors): void
    }

    class GeoPoint <<struct>> {
        + lat: double
        + lon: double
    }

    class Colors <<struct>> {
        + wallR: float
        + wallG: float
        + wallB: float
        + roofR: float
        + roofG: float
        + roofB: float
        + Colors()
        + Colors(wr, wg, wb, rr, rg, rb)
    }

    enum OSMGeometryType {
        Point
        LineString
        Polygon
    }

    enum OSMFeatureType {
        Unknown
        Building
        Road
        PedestrianRoad
        Bridge
        Water
        Vegetation
        Landuse
        Railway
        Amenity
    }
}

' ==================================================
' ПОСТРОЕНИЕ ДОРОЖНОГО ГРАФА
' ==================================================

package "Построение дорожного графа" {

    class RoadClassifier {
        + classify(features: QVector<OSMFeature>): QVector<ClassifiedRoad>
        - classifyFeature(feature: OSMFeature, lanes: int): RoadCategory
        - getLanes(tags: QJsonObject): int
    }

    class ClassifiedRoad <<struct>> {
        + feature: OSMFeature
        + category: RoadCategory
        + lanes: int
    }

    class RoadGraphBuilder {
        - settings: Settings
        - nodeLookup: QHash<QString, quint32>
        + RoadGraphBuilder()
        + RoadGraphBuilder(settings: Settings)
        + build(roads: QVector<ClassifiedRoad>): RoadGraph
        - getOrCreateNode(graph: RoadGraph, point: GeoPoint, layer: int): quint32
        - calculateDistance(a: GeoPoint, b: GeoPoint): double
        - getLayer(tags: QJsonObject): int
        - processFeature(graph: RoadGraph, road: ClassifiedRoad): void
    }

    class Settings <<struct>> {
        + coordinateToleranceMeters: double
    }

    class RoadGraph {
        + nodes: QVector<RoadNode>
        + edges: QVector<RoadEdge>
        + clear(): void
        + addNode(lat: double, lon: double): quint32
        + addEdge(from: quint32, to: quint32, length: double): quint32
        + nodeCount(): int
        + edgeCount(): int
        + getEdges(nodeId: quint32): QVector<quint32>
    }

    class RoadNode <<struct>> {
        + id: quint32
        + lat: double
        + lon: double
        + edges: QVector<quint32>
    }

    class RoadEdge <<struct>> {
        + id: quint32
        + from: quint32
        + to: quint32
        + featureId: qint64
        + length: double
        + highway: QString
        + name: QString
        + layer: int
        + oneWay: bool
        + isBridge: bool
        + isTunnel: bool
        + isPedestrian: bool
        + isReverse: bool
        + category: RoadCategory
        + lanes: int
    }

    enum RoadCategory {
        Pedestrian
        Car1Lane
        Car2Lanes
        Car3Lanes
        Car4Lanes
        Car5PlusLanes
        CarUnknownLanes
        Motorway
        Unknown
    }
}

' ==================================================
' ЦИФРОВАЯ МОДЕЛЬ РЕЛЬЕФА
' ==================================================

package "Модель рельефа" {

    class DEMData <<struct>> {
        + width: int
        + height: int
        + elevation: vector<float>
        + geoTransform: double[6]
        + projectionWkt: QString
        + minElevation: float
        + maxElevation: float
    }
}

' ==================================================
' СОХРАНЕНИЕ ПРОЕКТА
' ==================================================

package "Сохранение проекта" {

    class ProjectSerializer {
        + {static} save(fileName: QString, dem: DEMData, features: QVector<OSMFeature>, verticalScale: float, error: QString*): bool
        + {static} load(fileName: QString, dem: DEMData, features: QVector<OSMFeature>, verticalScale: float, error: QString*): bool
    }
}

' ==================================================
' НАСЛЕДОВАНИЕ QT
' ==================================================

MainWindow --|> QMainWindow
GLWidget --|> QOpenGLWidget
GLWidget --|> QOpenGLFunctions
RoadGraphWindow --|> QMainWindow
OSMDataLoader --|> QObject
OpenTopographyLoader --|> QObject

' ==================================================
' СВЯЗИ ПОЛЬЗОВАТЕЛЬСКОГО ИНТЕРФЕЙСА
' ==================================================

MainWindow --> GLWidget : отображает сцену
MainWindow --> OSMDataLoader : загружает OSM
MainWindow --> OpenTopographyLoader : загружает DEM
MainWindow ..> OSMDataParser : parse()
MainWindow ..> DEMReader : loadDem()
MainWindow ..> ProjectSerializer : save() / load()
MainWindow ..> RoadClassifier : classify()
MainWindow ..> RoadGraphBuilder : build()
MainWindow ..> RoadGraphWindow : открывает окно
MainWindow --> RoadGraph : хранит граф
MainWindow ..> RoadCategory : фильтрация категорий

FeatureDispatcher --> GLWidget : передаёт объекты
FeatureDispatcher ..> OSMFeature : обрабатывает объекты

RoadGraphWindow ..> RoadGraph : отображает граф

' ==================================================
' СВЯЗИ ОБРАБОТКИ OSM
' ==================================================

OSMDataParser ..> OSMClassifier : классификация тегов
OSMDataParser ..> OSMFeature : создаёт объекты
OSMClassifier ..> OSMFeatureType : определяет тип
OSMFeature --> OSMGeometryType
OSMFeature --> OSMFeatureType
OSMFeature *-- GeoPoint : геометрия
OSMFeature *-- Colors : цветовые параметры

' ==================================================
' СВЯЗИ DEM
' ==================================================

DEMReader ..> DEMData : заполняет
GLWidget *-- DEMData : хранит
ProjectSerializer ..> DEMData : сохраняет / загружает

' ==================================================
' СВЯЗИ ДОРОЖНОГО ГРАФА
' ==================================================

RoadClassifier ..> OSMFeature : классифицирует
RoadClassifier ..> ClassifiedRoad : формирует
ClassifiedRoad *-- OSMFeature
ClassifiedRoad --> RoadCategory

RoadGraphBuilder ..> ClassifiedRoad : обрабатывает
RoadGraphBuilder ..> RoadGraph : строит
RoadGraphBuilder --> Settings

RoadGraph *-- RoadNode
RoadGraph *-- RoadEdge
RoadEdge --> RoadCategory

ProjectSerializer ..> OSMFeature : сохраняет / загружает

' ==================================================
' QT-ВЛАДЕНИЕ В СЕТЕВЫХ КОМПОНЕНТАХ
' ==================================================

OSMDataLoader --> QNetworkAccessManager
OSMDataLoader --> QNetworkReply
OpenTopographyLoader --> QNetworkAccessManager

@enduml

```