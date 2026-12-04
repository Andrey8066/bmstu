```plantuml

@startuml
title Классификация дорог и построение дорожного графа

autonumber

actor "Пользователь" as User
participant "MainWindow" as MW
participant "RoadClassifier" as Classifier
participant "RoadGraphBuilder" as Builder
participant "RoadGraph" as Graph
participant "RoadGraphWindow" as GraphWindow
participant "QGraphicsScene" as Scene

== Классификация дорог ==

User -> MW: Загружает данные OSM
activate MW

MW -> Classifier: classify(osmFeatures)
activate Classifier

loop Для каждого OSMFeature
    Classifier -> Classifier: classifyFeature(feature)
    Classifier -> Classifier: getLanes(tags)

    alt Объект не является поддерживаемой дорогой
        Classifier -> Classifier: Пропуск объекта
    else Дорога распознана
        Classifier -> Classifier: Формирование ClassifiedRoad
    end
end

Classifier --> MW: QVector<ClassifiedRoad>
deactivate Classifier

MW -> MW: Сохранение classifiedRoads
deactivate MW

== Построение графа ==

User -> MW: Нажимает «Построить граф»
activate MW

alt classifiedRoads пуст
    MW -> User: Предупреждение об отсутствии дорожных данных

else selectedCategories пуст
    MW -> User: Предупреждение о необходимости выбора категорий

else Данные доступны

    MW -> MW: Фильтрация classifiedRoads\nпо selectedCategories

    alt roadsToBuild пуст
        MW -> User: Дороги выбранных категорий не найдены

    else Найдены подходящие дороги

        create Builder
        MW -> Builder: RoadGraphBuilder()
        activate Builder

        MW -> Builder: build(roadsToBuild)

        Builder -> Graph: Создание локального RoadGraph
        activate Graph
        Graph --> Builder: Пустой граф
        deactivate Graph

        Builder -> Builder: nodeLookup.clear()

        loop Для каждой ClassifiedRoad
            Builder -> Builder: processFeature(road)
            Builder -> Builder: Получение геометрии и тегов

            alt Геометрия содержит менее 2 точек
                Builder -> Builder: Пропуск объекта

            else Геометрия корректна

                loop Для каждой пары соседних точек

                    Builder -> Builder: calculateDistance(a, b)

                    alt Длина сегмента меньше 0.01 м
                        Builder -> Builder: Пропуск сегмента

                    else Сегмент корректен

                        Builder -> Builder: getOrCreateNode(a, layer)

                        alt Вершина не найдена
                            Builder -> Graph: addNode(lat, lon)
                            activate Graph
                            Graph --> Builder: nodeId
                            deactivate Graph
                        else Вершина найдена
                            Builder -> Builder: Использование существующего nodeId
                        end

                        Builder -> Builder: getOrCreateNode(b, layer)

                        alt Вторая вершина не найдена
                            Builder -> Graph: addNode(lat, lon)
                            activate Graph
                            Graph --> Builder: nodeId
                            deactivate Graph
                        else Вторая вершина найдена
                            Builder -> Builder: Использование существующего nodeId
                        end

                        alt from == to
                            Builder -> Builder: Пропуск сегмента

                        else Вершины различаются

                            alt oneWay == -1
                                Builder -> Graph: addEdge(to, from, length)
                                Builder -> Builder: Заполнение атрибутов ребра

                            else Обычное направление
                                Builder -> Graph: addEdge(from, to, length)
                                Builder -> Builder: Заполнение атрибутов ребра

                                opt Дорога двусторонняя
                                    Builder -> Graph: addEdge(to, from, length)
                                    Builder -> Builder: Заполнение атрибутов обратного ребра
                                end
                            end
                        end
                    end
                end
            end
        end

        Builder --> MW: Возврат RoadGraph
        deactivate Builder

        MW -> MW: Присваивание результата roadGraph

        MW -> User: Сообщение об успешном построении графа

        create GraphWindow
        MW -> GraphWindow: RoadGraphWindow(roadGraph)
        activate GraphWindow

        GraphWindow -> Scene: Создание QGraphicsScene
        GraphWindow -> GraphWindow: Создание QGraphicsView

        GraphWindow -> GraphWindow: drawGraph(graph)
        GraphWindow -> Scene: clear()

        loop Для каждого ребра
            GraphWindow -> Scene: addLine()
        end

        GraphWindow -> GraphWindow: Определение соседей вершин

        loop Для каждой вершины
            alt Степень вершины равна 1 или не меньше 3
                GraphWindow -> Scene: addEllipse()
            else Обычная промежуточная вершина
                GraphWindow -> GraphWindow: Пропуск отрисовки вершины
            end
        end

        GraphWindow -> GraphWindow: fitInView()
        GraphWindow -> MW: Окно графа создано
        GraphWindow --> MW: Конструктор завершён

        MW -> GraphWindow: show()
        deactivate GraphWindow

        MW --> User: Отображение дорожного графа
    end
end

deactivate MW
@enduml

```