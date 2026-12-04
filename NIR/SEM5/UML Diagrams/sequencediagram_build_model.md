```plantuml
@startuml
title Загрузка и обработка данных OSM и DEM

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

== Запуск загрузки ==

MW -> OSM: setArea(latitude, longitude, radius)
MW -> OSM: fetchOSMData("all", timeout)
activate OSM

OSM -> OSM: buildOverpassQuery(timeout, "all")
OSM -> OSM: Формирование BBox
OSM -> API: POST Overpass QL
deactivate OSM

MW -> MW: Расчёт границ области DEM

MW -> DEMLoader: downloadDEM(south, north, west, east, outputFile)
activate DEMLoader

DEMLoader -> DEMLoader: Проверка координат и API-ключа
DEMLoader -> DEMAPI: GET GeoTIFF
deactivate DEMLoader

note over MW, DEMLoader
Загрузка OSM и DEM выполняется
асинхронно и независимо
end note

par Получение и обработка OSM

    API --> OSM: HTTP-ответ с JSON
    activate OSM

    OSM -> OSM: Проверка HTTP-статуса и JSON

    alt Ошибка загрузки или некорректный JSON
        OSM --> MW: errorOccurred(error)
        MW -> MW: Вывод сообщения об ошибке

    else Получен корректный JSON
        OSM -> OSM: Извлечение массива elements

        OSM -> OSM: emit dataLoaded(elements, queryType)

        OSM -> OSM: saveToJSONFile(elements)
        OSM --> MW: dataLoaded(elements, queryType)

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

        MW -> MW: Сохранение sceneData.features
        MW -> GL: updateScene()

        MW -> RoadClass: classify(sceneData.features)
        activate RoadClass

        loop Для каждого OSMFeature
            RoadClass -> RoadClass: classifyFeature()
            RoadClass -> RoadClass: getLanes()
        end

        RoadClass --> MW: QVector<ClassifiedRoad>
        deactivate RoadClass

        MW -> MW: Сохранение classifiedRoads
        MW -> MW: Сброс roadGraph
        MW -> MW: Сброс фильтров категорий

        deactivate MW
    end

    deactivate OSM

else Получение и обработка DEM

    DEMAPI --> DEMLoader: Ответ с GeoTIFF
    activate DEMLoader

    DEMLoader -> DEMLoader: Проверка HTTP-статуса
    DEMLoader -> DEMLoader: Проверка формата GeoTIFF

    alt Ошибка загрузки или неверный формат
        DEMLoader --> MW: downloadError(error)
        MW -> MW: Вывод сообщения об ошибке

    else GeoTIFF корректен
        DEMLoader -> DEMLoader: Сохранение GeoTIFF
        DEMLoader --> MW: downloadFinished(fileName)

        activate MW

        MW -> DEMReader: loadDem(fileName, loadedDem)
        activate DEMReader

        DEMReader -> DEMReader: Чтение GeoTIFF через GDAL
        DEMReader -> DEMReader: Формирование DEMData

        DEMReader --> MW: Результат загрузки
        deactivate DEMReader

        alt DEM успешно загружена
            MW -> MW: Сохранение sceneData.dem
            MW -> GL: updateScene()
            MW --> User: Уведомление об успешной загрузке DEM

        else Ошибка чтения DEM
            MW -> MW: Вывод сообщения об ошибке
        end

        deactivate MW
    end

    deactivate DEMLoader

end

@enduml
```