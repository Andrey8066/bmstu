#include "coordinatetransformer.hpp"

#include <QtMath>

#include <algorithm>
#include <cmath>
#include <cstddef>

CoordinateTransformer::CoordinateTransformer(const DEMData *dem,
                                             float verticalScaleCoefficient)
    : dem_(dem), verticalScaleCoefficient_(verticalScaleCoefficient) {}

void CoordinateTransformer::setDEM(const DEMData *dem) { dem_ = dem; }

void CoordinateTransformer::setVerticalScaleCoefficient(float value) {
  if (std::isfinite(value) && value > 0.0f)
    verticalScaleCoefficient_ = value;
}

bool CoordinateTransformer::isValid() const {
  if (!dem_ || dem_->width < 2 || dem_->height < 2)
    return false;

  const std::size_t required =
      static_cast<std::size_t>(dem_->width) * dem_->height;
  return dem_->elevation.size() >= required;
}

TerrainSize CoordinateTransformer::calculateTerrainSize() const {
  TerrainSize result;

  if (!dem_ || dem_->width < 2 || dem_->height < 2)
    return result;

  const double *gt = dem_->geoTransform;

  const double centerLat = gt[3] + 0.5 * (dem_->width - 1) * gt[4] +
                           0.5 * (dem_->height - 1) * gt[5];

  const double metersPerDegreeLat = 111132.0;
  const double metersPerDegreeLon =
      111320.0 * std::cos(qDegreesToRadians(centerLat));

  const double dxLon = (dem_->width - 1) * gt[1];
  const double dxLat = (dem_->width - 1) * gt[4];
  const double dyLon = (dem_->height - 1) * gt[2];
  const double dyLat = (dem_->height - 1) * gt[5];

  const double physicalWidth =
      std::hypot(dxLon * metersPerDegreeLon, dxLat * metersPerDegreeLat);
  const double physicalHeight =
      std::hypot(dyLon * metersPerDegreeLon, dyLat * metersPerDegreeLat);
  const double maxDimension = std::max(physicalWidth, physicalHeight);

  if (!std::isfinite(maxDimension) || maxDimension <= 0.0)
    return result;

  result.width = static_cast<float>(2.0 * physicalWidth / maxDimension);
  result.height = static_cast<float>(2.0 * physicalHeight / maxDimension);
  return result;
}

float CoordinateTransformer::metersToScene() const {
  if (!dem_ || dem_->width < 2 || dem_->height < 2)
    return 0.0f;

  const double *gt = dem_->geoTransform;
  const double centerLat = gt[3] + 0.5 * (dem_->width - 1) * gt[4] +
                           0.5 * (dem_->height - 1) * gt[5];
  const double metersPerDegreeLat = 111132.0;
  const double metersPerDegreeLon =
      111320.0 * std::cos(qDegreesToRadians(centerLat));

  const double physicalWidth =
      std::hypot((dem_->width - 1) * gt[1] * metersPerDegreeLon,
                 (dem_->width - 1) * gt[4] * metersPerDegreeLat);
  const double physicalHeight =
      std::hypot((dem_->height - 1) * gt[2] * metersPerDegreeLon,
                 (dem_->height - 1) * gt[5] * metersPerDegreeLat);
  const double maxDimension = std::max(physicalWidth, physicalHeight);

  if (!std::isfinite(maxDimension) || maxDimension <= 0.0)
    return 0.0f;

  return static_cast<float>(2.0 / maxDimension);
}

float CoordinateTransformer::verticalScale() const {
  if (!dem_)
    return 0.001f;

  const float elevationRange = dem_->maxElevation - dem_->minElevation;
  return elevationRange > 0.0f ? verticalScaleCoefficient_ / elevationRange
                               : 0.001f;
}

bool CoordinateTransformer::geoToPixel(const GeoPoint &point, double &pixelX,
                                       double &pixelY) const {
  if (!dem_ || dem_->width < 2 || dem_->height < 2)
    return false;

  const double *gt = dem_->geoTransform;
  const double determinant = gt[1] * gt[5] - gt[2] * gt[4];
  if (std::abs(determinant) < 1e-15)
    return false;

  const double dx = point.lon - gt[0];
  const double dy = point.lat - gt[3];

  // Смещение на половину пикселя сохраняет исходную привязку DEM.
  pixelX = (gt[5] * dx - gt[2] * dy) / determinant - 0.5;
  pixelY = (-gt[4] * dx + gt[1] * dy) / determinant - 0.5;
  return std::isfinite(pixelX) && std::isfinite(pixelY);
}

bool CoordinateTransformer::pixelToGeo(double pixelX, double pixelY,
                                       GeoPoint &point) const {
  if (!dem_ || dem_->width < 2 || dem_->height < 2)
    return false;

  const double *gt = dem_->geoTransform;
  const double x = pixelX + 0.5;
  const double y = pixelY + 0.5;

  point.lon = gt[0] + x * gt[1] + y * gt[2];
  point.lat = gt[3] + x * gt[4] + y * gt[5];
  return std::isfinite(point.lon) && std::isfinite(point.lat);
}

bool CoordinateTransformer::pixelToScene(double pixelX, double pixelY,
                                         QVector2D &position) const {
  if (!dem_ || dem_->width < 2 || dem_->height < 2)
    return false;

  const TerrainSize size = calculateTerrainSize();
  if (size.width <= 0.0f || size.height <= 0.0f)
    return false;

  const float sceneX =
      (static_cast<float>(pixelX) / (dem_->width - 1) - 0.5f) * size.width;
  const float rowDirection = dem_->geoTransform[5] < 0.0 ? -1.0f : 1.0f;
  const float sceneZ =
      -rowDirection * (static_cast<float>(pixelY) / (dem_->height - 1) - 0.5f) *
      size.height;

  position = QVector2D(sceneX, sceneZ);
  return true;
}

bool CoordinateTransformer::sceneToPixel(const QVector2D &position,
                                         double &pixelX, double &pixelY) const {
  if (!dem_ || dem_->width < 2 || dem_->height < 2)
    return false;

  const TerrainSize size = calculateTerrainSize();
  if (size.width <= 0.0f || size.height <= 0.0f)
    return false;

  const double rowDirection = dem_->geoTransform[5] < 0.0 ? -1.0 : 1.0;
  pixelX = (position.x() / size.width + 0.5) * (dem_->width - 1);
  pixelY =
      (0.5 - position.y() / (rowDirection * size.height)) * (dem_->height - 1);
  return std::isfinite(pixelX) && std::isfinite(pixelY);
}

bool CoordinateTransformer::sampleElevation(double pixelX, double pixelY,
                                            float &elevation) const {
  if (!isValid())
    return false;

  const int width = dem_->width;
  const int height = dem_->height;

  if (pixelX < 0.0 || pixelY < 0.0 || pixelX > width - 1 || pixelY > height - 1)
    return false;

  const int x0 = static_cast<int>(std::floor(pixelX));
  const int y0 = static_cast<int>(std::floor(pixelY));
  const int x1 = std::min(x0 + 1, width - 1);
  const int y1 = std::min(y0 + 1, height - 1);

  const float fx = static_cast<float>(pixelX - x0);
  const float fy = static_cast<float>(pixelY - y0);

  const auto at = [&](int x, int y) -> float {
    return dem_->elevation[static_cast<std::size_t>(y) * width + x];
  };

  const float z00 = at(x0, y0);
  const float z10 = at(x1, y0);
  const float z01 = at(x0, y1);
  const float z11 = at(x1, y1);

  if (!std::isfinite(z00) || !std::isfinite(z10) || !std::isfinite(z01) ||
      !std::isfinite(z11))
    return false;

  // Та же диагональ b-c, которая используется при триангуляции рельефа.
  if (fx + fy <= 1.0f) {
    elevation = z00 * (1.0f - fx - fy) + z10 * fx + z01 * fy;
  } else {
    elevation = z10 * (1.0f - fy) + z01 * (1.0f - fx) + z11 * (fx + fy - 1.0f);
  }
  return true;
}

bool CoordinateTransformer::groundHeightAtScene(const QVector2D &position,
                                                float &groundY) const {
  double pixelX = 0.0;
  double pixelY = 0.0;
  if (!sceneToPixel(position, pixelX, pixelY))
    return false;

  float elevation = 0.0f;
  if (!sampleElevation(pixelX, pixelY, elevation))
    return false;

  if (!dem_)
    return false;
  groundY = (elevation - dem_->minElevation) * verticalScale();
  return true;
}

bool CoordinateTransformer::geoToScene(const GeoPoint &point,
                                       ScenePoint &result) const {
  double pixelX = 0.0;
  double pixelY = 0.0;
  if (!geoToPixel(point, pixelX, pixelY))
    return false;

  float elevation = 0.0f;
  if (!sampleElevation(pixelX, pixelY, elevation))
    return false;

  if (!pixelToScene(pixelX, pixelY, result.position))
    return false;

  result.groundY = (elevation - dem_->minElevation) * verticalScale();
  return true;
}

double CoordinateTransformer::geoDistanceMeters(const GeoPoint &a,
                                                const GeoPoint &b) {
  constexpr double earthRadius = 6371000.0;
  const double lat1 = qDegreesToRadians(a.lat);
  const double lat2 = qDegreesToRadians(b.lat);
  const double dLat = lat2 - lat1;
  const double dLon = qDegreesToRadians(b.lon - a.lon);
  const double sinLat = std::sin(dLat * 0.5);
  const double sinLon = std::sin(dLon * 0.5);
  const double h =
      sinLat * sinLat + std::cos(lat1) * std::cos(lat2) * sinLon * sinLon;
  return earthRadius * 2.0 * std::asin(std::sqrt(std::clamp(h, 0.0, 1.0)));
}
