
@startuml
title Загрузка и обработка OSM и DEM

autonumber

actor "Пользователь" as User
participant "MainWindow" as MW
participant "OSMDataLoader" as OSM
participant "Overpass API" as API
participant "OSMDataParser" as Parser
participant "OSMClassifier" as Classifier
participant "RoadClassifier" as RoadClass
participant "OpenTopographyLoader" as DEMLoader
participant "OpenTopography API" as DEMAPI
participant "DEMReader" as DEMReader
participant "GLWidget" as GL

User -> MW: Нажимает «Загрузить область»
activate MW

MW -> OSM: setArea(latitude, longitude, radius)
MW -> OSM: fetchOSMData("all", timeout)
activate OSM
OSM -> OSM: buildOverpassQuery()
OSM -> OSM: Формирование BBox
OSM -> API: POST Overpass QL
deactivate OSM

MW -> MW: Расчёт границ области DEM
MW -> DEMLoader: downloadDEM(south, north, west, east, outputFile)
activate DEMLoader
DEMLoader -> DEMLoader: Проверка координат и API-ключа
DEMLoader -> DEMAPI: GET GeoTIFF
deactivate DEMLoader

par Получение и обработка OSM

    API --> OSM: JSON-ответ
    activate OSM
    OSM -> OSM: Проверка HTTP и JSON
    OSM -> OSM: Извлечение массива elements

    OSM -> OSM: emit dataLoaded(elements, queryType)

    OSM -> OSM: saveToJSONFile()
    OSM --> MW: dataLoaded(elements, queryType)
    deactivate OSM

    activate MW
    MW -> Parser: parse(elements)
    activate Parser

    loop Для каждого OSM-объекта
        Parser -> Classifier: classify(tags)
        activate Classifier
        Classifier --> Parser: OSMFeatureType
        deactivate Classifier
        Parser -> Parser: Формирование OSMFeature
    end

    Parser --> MW: QVector<OSMFeature>
    deactivate Parser

    MW -> GL: setFeatures(osmFeatures)

    MW -> RoadClass: classify(osmFeatures)
    activate RoadClass
    loop Для каждого OSMFeature
        RoadClass -> RoadClass: classifyFeature()
    end
    RoadClass --> MW: QVector<ClassifiedRoad>
    deactivate RoadClass

    MW -> MW: Сброс построенного графа
    MW -> MW: Сброс фильтров категорий
    deactivate MW

else Получение DEM

    DEMAPI --> DEMLoader: GeoTIFF
    activate DEMLoader
    DEMLoader -> DEMLoader: Проверка HTTP и формата GeoTIFF
    DEMLoader -> DEMLoader: Сохранение файла
    DEMLoader --> MW: downloadFinished(fileName)
    deactivate DEMLoader

    activate MW
    MW -> DEMReader: loadDem(fileName, dem)
    activate DEMReader
    DEMReader -> DEMReader: Чтение GeoTIFF через GDAL
    DEMReader -> DEMReader: Формирование DEMData
    DEMReader --> MW: bool
    deactivate DEMReader

    alt DEM успешно загружена
        MW -> GL: setDEM(dem)
        GL --> MW: Данные рельефа установлены
    else Ошибка чтения DEM
        MW -> MW: QMessageBox::warning()
    end
    deactivate MW

end

@enduml
