#pragma once

#include "demreader.hpp"
#include "osmfeature.hpp"

#include <QVector2D>

struct ScenePoint {
  QVector2D position;
  float groundY = 0.0f;
};

struct TerrainSize {
  float width = 0.0f;
  float height = 0.0f;
};

// Преобразования между географическими координатами, пикселями DEM
// и координатами трёхмерной сцены.
class CoordinateTransformer {
public:
  CoordinateTransformer() = default;
  explicit CoordinateTransformer(const DEMData *dem,
                                 float verticalScaleCoefficient = 0.12f);

  void setDEM(const DEMData *dem);
  void setVerticalScaleCoefficient(float value);

  bool isValid() const;

  TerrainSize calculateTerrainSize() const;
  float metersToScene() const;
  float verticalScale() const;

  bool geoToPixel(const GeoPoint &point, double &pixelX, double &pixelY) const;
  bool pixelToGeo(double pixelX, double pixelY, GeoPoint &point) const;

  bool pixelToScene(double pixelX, double pixelY, QVector2D &position) const;
  bool sceneToPixel(const QVector2D &position, double &pixelX,
                    double &pixelY) const;

  bool sampleElevation(double pixelX, double pixelY, float &elevation) const;
  bool groundHeightAtScene(const QVector2D &position, float &groundY) const;
  bool geoToScene(const GeoPoint &point, ScenePoint &result) const;

  static double geoDistanceMeters(const GeoPoint &a, const GeoPoint &b);

private:
  const DEMData *dem_ = nullptr; // Не владеет DEMData.
  float verticalScaleCoefficient_ = 0.12f;
};
