#pragma once

#include "coordinatetransformer.hpp"
#include "scenedata.hpp"

#include <QMatrix4x4>
#include <QOpenGLBuffer>
#include <QOpenGLFunctions>
#include <QOpenGLShaderProgram>
#include <QOpenGLWidget>
#include <QPoint>
#include <QSet>
#include <QVector>

#include <vector>

class QMouseEvent;
class QWheelEvent;

class GLWidget : public QOpenGLWidget, protected QOpenGLFunctions {
public:
  explicit GLWidget(QWidget *parent = nullptr);
  ~GLWidget() override;

  void setSceneData(SceneData *data);
  void updateScene();

  void addBuildingFeature(const OSMFeature &feature);
  void addRoadFeature(const OSMFeature &feature);
  void addRoadAreaFeature(const OSMFeature &feature);
  void addWaterAreaFeature(const OSMFeature &feature);
  void addWaterLineFeature(const OSMFeature &feature);
  void addVegetationAreaFeature(const OSMFeature &feature);
  void addVegetationPointFeature(const OSMFeature &feature);
  void addLanduseAreaFeature(const OSMFeature &feature);
  void addRailwayFeature(const OSMFeature &feature);
  void addAmenityPointFeature(const OSMFeature &feature);
  void addAmenityAreaFeature(const OSMFeature &feature);
  void addTrafficSignalFeature(const OSMFeature &feature);

  const DEMData &getDEM() const;
  const QVector<OSMFeature> &getFeatures() const;
  float getVerticalScale() const;
  void setVerticalScale(float value);
  void setHighlightedFeatures(const QSet<qint64> &ids);

protected:
  void initializeGL() override;
  void resizeGL(int width, int height) override;
  void paintGL() override;
  void mousePressEvent(QMouseEvent *event) override;
  void mouseMoveEvent(QMouseEvent *event) override;
  void wheelEvent(QWheelEvent *event) override;

private:
  struct BridgeProfile {
    bool valid = false;
    double refLat = 0.0;
    double refLon = 0.0;
    double axisX = 0.0;
    double axisY = 0.0;
    double minAlong = 0.0;
    double maxAlong = 0.0;
    float heightMeters = 5.0f;
    float rampLength = 20.0f;
  };

  struct Vertex {
    float x, y, z;
    float r, g, b;
  };

  void rebuildMesh();
  void rebuildFeatureMesh();
  BridgeProfile buildBridgeProfile(const QVector<const OSMFeature *> &) const;
  QVector<QVector<const OSMFeature *>> groupBridges() const;
  void appendBuilding(const OSMFeature &);
  void appendPolygon(const OSMFeature &, float heightOffset = 0.0f);
  void appendLine(const OSMFeature &, float widthMeters, float heightOffset);
  void appendPoint(const OSMFeature &, float sizeMeters,
                   float heightOffset = 0.0f);
  void appendTrafficSignal(const OSMFeature &feature,
                           float heightOffset = 0.003f);
  void uploadTerrainBuffer();
  void uploadFeatureBuffer();
  void addFeature(const OSMFeature &);
  void addVertex(std::vector<Vertex> &, const QVector2D &, float y, float r,
                 float g, float b);

  QOpenGLShaderProgram shaderProgram;
  QOpenGLBuffer vertexBuffer{QOpenGLBuffer::VertexBuffer};
  QOpenGLBuffer featureBuffer{QOpenGLBuffer::VertexBuffer};
  std::vector<Vertex> vertices;
  std::vector<Vertex> featureVertices;

  SceneData *sceneData = nullptr;
  CoordinateTransformer coordinateTransformer;

  bool meshReady = false;
  bool shaderReady = false;
  float rotationX = 35.0f;
  float rotationZ = -25.0f;
  float zoom = 3.0f;
  float panX = 0.0f;
  float panY = 0.0f;
  float verticalScaleCoefficient = 0.12f;
  QPoint lastMousePosition;
  QSet<qint64> highlightedFeatureIds;
};
