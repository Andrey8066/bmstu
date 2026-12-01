```plantuml
@startuml


package "Графика"  {
    class MainWindow{
        - void onLoadButtonClicked()
        - void onLoadOsmJsonButtonClicked()
        - void onSaveProjectButtonClicked()
        - void onOpenProjectButtonClicked()
        - void onDemButtonClicked()
        - void onRoadCategoryChanged()
        - void onBuildGraphClicked()
        - void demLoaderFinished(QString fileName)
        - void loadOSMFeatures(const QJsonArray &elements)
        - void setupRoadMenu()
        - void updateRoadMenuText()
        - void updateRoadHighlight()
        - GLWidget *glWidget = nullptr
        - OSMDataLoader *loader = nullptr
        - OpenTopographyLoader *demLoader = nullptr
        - QVector<OSMFeature> osmFeatures
        - QVector<RoadClassifier::ClassifiedRoad> classifiedRoads
        - QSet<int> selectedCategories
        - RoadGraph roadGraph
    }
    class GLWidget{}
    class RoadGraphWindow{}
}
package "Работа с рельефом" {
    class OpenTopographyLoader{}
    class DEMReader{}
}
package "Работа с данными OSM"{
class OSMClassifier {}
class OSMDataParser {}
class OSMGeometryType {}
class OSMFeatureType  {}
class OSMFeature {}
class OSMDataLoader{}
}
package "Построение графа дорог"{
class ProjectSerializer {}
class RoadCategory {}
class RoadClassifier {}
class RoadGraphBuilder {}
class RoadGraph {}
}

MainWindow --> GLWidget
MainWindow --> OSMDataLoader
MainWindow --> OSMDataParser
MainWindow --> RoadGraphBuilder
MainWindow --> RoadGraphWindow
MainWindow --> RoadClassifier
MainWindow --> OpenTopographyLoader
MainWindow --> ProjectSerializer

RoadGraphWindow --> RoadGraph

OSMDataParser --> OSMClassifier
OSMDataParser --> OSMGeometryType
OSMClassifier --> OSMFeature
OSMFeature --> OSMFeatureType
OSMFeature --> OSMGeometryType

GLWidget --> DEMReader

GLWidget --> OSMGeometryType

RoadGraphBuilder --> RoadGraph
RoadGraphBuilder --> RoadClassifier
RoadClassifier --> RoadCategory

@enduml
```