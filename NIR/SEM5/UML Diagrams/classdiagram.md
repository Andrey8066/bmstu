```plantuml

@startuml

skinparam classAttributeIconSize 0
skinparam packageStyle rectangle
skinparam linetype ortho
skinparam shadowing false
skinparam defaultFontSize 14
skinparam classFontSize 15
skinparam packageFontSize 16
skinparam nodesep 25
skinparam ranksep 30

' ==========================================
' ПОЛЬЗОВАТЕЛЬСКИЙ ИНТЕРФЕЙС
' ==========================================

package "Пользовательский интерфейс" {

    class MainWindow {
        - sceneData: SceneData
        - roadGraph: RoadGraph
        + onLoadButtonClicked()
        + onBuildGraphClicked()
        + onSaveProjectButtonClicked()
        + onOpenProjectButtonClicked()
    }

    class GLWidget {
        - sceneData: SceneData*
        - zoom: float
        - verticalScaleCoefficient: float
        + setSceneData()
        + updateScene()
        + setVerticalScale()
        + setHighlightedFeatures()
        # initializeGL()
        # paintGL()
    }

    class RoadGraphWindow {
        - scene: QGraphicsScene*
        - view: QGraphicsView*
        + drawGraph()
    }

    class FeatureDispatcher {
        - m_widget: GLWidget*
        + dispatch()
        + dispatchAll()
    }
}

' ==========================================
' ЗАГРУЗКА И ОБРАБОТКА ДАННЫХ
' ==========================================

package "Загрузка данных" {

    class OSMDataLoader {
        - servers: QStringList
        - defaultArea: OSMDataLoaderArea
        + fetchOSMData()
        + setArea()
        + buildOverpassQuery()
        + dataLoaded()
        + errorOccurred()
    }

    class OpenTopographyLoader {
        + downloadDEM()
        + downloadFinished()
        + downloadError()
    }

    class DEMReader {
        + {static} loadDem(): bool
    }

    class OSMDataParser {
        + {static} parse(): QVector<OSMFeature>
        + {static} loadFile(): bool
    }

    class OSMClassifier {
        + {static} classify(): OSMFeatureType
    }

    class OSMDataLoaderArea <<struct>> {
        + lat: double
        + lon: double
        + width: double
        + height: double
    }
}

' ==========================================
' МОДЕЛЬ ДАННЫХ
' ==========================================

package "Модель данных" {

    class SceneData <<struct>> {
        + dem: DEMData
        + features: QVector<OSMFeature>
        + clear()
        + hasDEM()
        + hasFeatures()
    }

    class DEMData <<struct>> {
        + width: int
        + height: int
        + elevation: vector<float>
    }

    class OSMFeature {
        - id: qint64
        - type: OSMFeatureType
        - geometry: QVector<GeoPoint>
        - tags: QJsonObject
        + getId()
        + getType()
        + getGeometry()
        + getTags()
    }

    class GeoPoint <<struct>> {
        + lat: double
        + lon: double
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

' ==========================================
' ПОСТРОЕНИЕ ДОРОЖНОГО ГРАФА
' ==========================================

package "Построение дорожного графа" {

    class RoadClassifier {
        + classify(): QVector<ClassifiedRoad>
    }

    class ClassifiedRoad <<struct>> {
        + feature: OSMFeature
        + category: RoadCategory
        + lanes: int
    }

    class RoadGraphBuilder {
        - settings: Settings
        + build(): RoadGraph
    }

    class Settings <<struct>> {
        + coordinateToleranceMeters: double
    }

    class RoadGraph {
        + nodes: QVector<RoadNode>
        + edges: QVector<RoadEdge>
        + clear()
        + addNode()
        + addEdge()
    }

    class RoadNode <<struct>> {
        + id: quint32
        + lat: double
        + lon: double
    }

    class RoadEdge <<struct>> {
        + from: quint32
        + to: quint32
        + length: double
        + oneWay: bool
        + category: RoadCategory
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

' ==========================================
' СОХРАНЕНИЕ ПРОЕКТА
' ==========================================

package "Сохранение проекта" {

    class ProjectSerializer {
        + {static} save(): bool
        + {static} load(): bool
    }
}

' ==========================================
' НАСЛЕДОВАНИЕ
' ==========================================

MainWindow --|> QMainWindow
RoadGraphWindow --|> QMainWindow

GLWidget --|> QOpenGLWidget
GLWidget --|> QOpenGLFunctions

OSMDataLoader --|> QObject
OpenTopographyLoader --|> QObject

' ==========================================
' ПОЛЬЗОВАТЕЛЬСКИЙ ИНТЕРФЕЙС
' ==========================================

MainWindow --> GLWidget : управляет отображением
MainWindow --> OSMDataLoader : загружает OSM
MainWindow --> OpenTopographyLoader : загружает DEM
MainWindow *-- SceneData : хранит данные сцены
MainWindow *-- RoadGraph : хранит построенный граф

MainWindow ..> OSMDataParser : обрабатывает OSM
MainWindow ..> DEMReader : загружает рельеф
MainWindow ..> RoadClassifier : классифицирует дороги
MainWindow ..> RoadGraphBuilder : строит граф
MainWindow ..> ProjectSerializer : сохраняет проект
MainWindow ..> RoadGraphWindow : открывает граф

GLWidget --> SceneData : отображает сцену

FeatureDispatcher --> GLWidget : передаёт объекты
FeatureDispatcher ..> OSMFeature : обрабатывает объекты

' ==========================================
' ЗАГРУЗКА И ОБРАБОТКА ДАННЫХ
' ==========================================

OSMDataLoader *-- OSMDataLoaderArea : хранит область загрузки

OSMDataParser ..> OSMClassifier : определяет тип объектов
OSMDataParser ..> OSMFeature : формирует объекты

OSMClassifier ..> OSMFeatureType : определяет тип

DEMReader ..> DEMData : загружает рельеф

' ==========================================
' МОДЕЛЬ ДАННЫХ
' ==========================================

SceneData *-- DEMData : содержит рельеф
SceneData *-- OSMFeature : содержит объекты OSM

OSMFeature *-- GeoPoint : содержит координаты
OSMFeature --> OSMGeometryType : тип геометрии
OSMFeature --> OSMFeatureType : тип объекта

' ==========================================
' ПОСТРОЕНИЕ ДОРОЖНОГО ГРАФА
' ==========================================

RoadClassifier ..> OSMFeature : анализирует объекты
RoadClassifier ..> ClassifiedRoad : формирует результат

ClassifiedRoad *-- OSMFeature : содержит исходный объект
ClassifiedRoad --> RoadCategory : категория дороги

RoadGraphBuilder ..> ClassifiedRoad : обрабатывает дороги
RoadGraphBuilder ..> RoadGraph : формирует граф
RoadGraphBuilder *-- Settings : хранит настройки

RoadGraph *-- RoadNode : содержит вершины
RoadGraph *-- RoadEdge : содержит рёбра

RoadEdge --> RoadCategory : категория дороги

RoadGraphWindow ..> RoadGraph : отображает граф

@enduml

```