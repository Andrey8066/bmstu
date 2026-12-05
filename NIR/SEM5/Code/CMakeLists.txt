cmake_minimum_required(VERSION 3.16)
project(Code VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTORCC ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

# Добавляем исходные файлы для загрузки OSM данных
add_executable(osm_loader
    src/demreader.cpp
    src/featuredispatcher.cpp
    src/geo_utils.hpp
    src/glwidget.hpp
    src/mainwindow.cpp
    src/osmclassifier.cpp
    src/osmdataloader.cpp
    src/osmdataparser.cpp
    src/osmfeature.hpp
    src/demreader.hpp
    src/featuredispatcher.hpp
    src/glwidget.cpp
    src/main.cpp
    src/mainwindow.hpp
    src/osmclassifier.hpp
    src/osmdataloader.hpp
    src/osmdataparser.hpp
    src/projectserializer.cpp
    src/projectserializer.hpp
    src/opentopographyloader.hpp
    src/opentopographyloader.cpp
    src/roadgraph.cpp
    src/roadgraph.hpp
    src/roadgraphbuilder.cpp
    src/roadgraphbuilder.hpp
    src/roadcategory.hpp
    src/roadclassifier.cpp
    src/roadclassifier.hpp
    src/roadgraphwindow.cpp
    src/roadgraphwindow.hpp
    src/scenedata.hpp
    src/coordinatetransformer.hpp
    src/coordinatetransformer.cpp
)

# Подключение Qt
find_package(Qt6 REQUIRED COMPONENTS Core Network Sql Widgets OpenGLWidgets)
find_package(GDAL REQUIRED)

target_link_libraries(osm_loader PRIVATE GDAL::GDAL Qt6::Core Qt6::Network Qt6::Sql Qt6::Widgets Qt6::OpenGLWidgets)

# Указываем директории исходных файлов
target_include_directories(osm_loader PRIVATE src)
target_include_directories(osm_loader PRIVATE third_party
)



