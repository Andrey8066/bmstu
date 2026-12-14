```plantuml

@startuml
skinparam classAttributeIconSize 0
skinparam packageStyle rectangle

package "Пользовательский интерфейс и управление проектом" {
  class MainWindow {
    +MainWindow(parent)
    -onLoadButtonClicked(): void
    -onLoadOsmJsonButtonClicked(): void
    -onSaveProjectButtonClicked(): void
    -onOpenProjectButtonClicked(): void
    -onDemButtonClicked(): void
    -onRoadCategoryChanged(): void
    -onBuildGraphClicked(): void
    -demLoaderFinished(fileName): void
    -onOsmDataLoaded(elements, queryType): void
    -setupRoadMenu(): void
    -updateRoadMenuText(): void
    -updateRoadHighlight(): void
  }
  class GLWidget
  class OSMDataLoader
  class OpenTopographyLoader
  class SceneData
  class RoadClassifier
  class RoadGraph
  class RoadGraphBuilder
  class RoadGraphWindow
  class ProjectSerializer {
    {static} +save(fileName, dem, features, verticalScale, error): bool
    {static} +load(fileName, dem, features, verticalScale, error): bool
  }
  class DEMReader
  class OSMDataParser
}

MainWindow *-- SceneData : хранит
MainWindow --> GLWidget : отображает сцену
MainWindow --> OSMDataLoader : получает данные OSM
MainWindow --> OpenTopographyLoader : загружает DEM
MainWindow ..> OSMDataParser : разбирает JSON-файл/ответ
MainWindow ..> DEMReader : читает DEM-файл
MainWindow ..> ProjectSerializer : сохранение и загрузка проекта
MainWindow ..> RoadClassifier : классификация дорог
MainWindow ..> RoadGraphBuilder : построение графа
MainWindow *-- RoadGraph : хранит построенный граф
MainWindow ..> RoadGraphWindow : открывает окно графа
@enduml
```