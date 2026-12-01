'use strict';

const { BlendMode } = require('affinity:common');
const { SVG11 } = require('/colours.js');
const { AddChildNodesCommandBuilder, CompoundCommandBuilder } = require('/commands.js');
const { Document } = require('/document.js');
const { FillDescriptor } = require('/fills.js');
const { Curve, PolyCurve } = require('/geometry.js');
const { LineStyleDescriptor } = require('/linestyle.js');
const { PolyCurveNodeDefinition, ContainerNodeDefinition } = require('/nodes.js');

function addGuide(definitions, points, name, fill, style) {
  const shape = PolyCurve.create();
  const first = points[0];
  const last = points[points.length - 1];

  for (let index = 0; index < points.length - 1; index += 1) {
    shape.addCurve(Curve.createLineXY(
      points[index][0], points[index][1],
      points[index + 1][0], points[index + 1][1]
    ));
  }

  const definition = PolyCurveNodeDefinition.create(
    shape, fill, FillDescriptor.createSolid(SVG11.cyan, BlendMode.Normal),
    style, FillDescriptor.createNone()
  );
  definition.userDescription = name;
  definitions.push(definition);
}

function main() {
  const document = Document.current;
  if (!document) {
    alert('Open the 1280 × 720 thumbnail SVG first.');
    return;
  }

  const noFill = FillDescriptor.createNone();
  const style = LineStyleDescriptor.createDefault(1.5);
  const definitions = [];

  addGuide(definitions, [[48, 48], [1232, 48], [1232, 672], [48, 672], [48, 48]],
    'Safe margins — keep key text and faces inside', noFill, style);
  addGuide(definitions, [[1000, 620], [1260, 620], [1260, 710], [1000, 710], [1000, 620]],
    'Duration overlay area — keep important text clear', noFill, style);
  addGuide(definitions, [[427, 0], [427, 720]],
    'Tutorial panel guide — 450 px panel example', noFill, style);

  const layer = AddChildNodesCommandBuilder.create();
  layer.addNode(ContainerNodeDefinition.create('Thumbnail Guides — hide before export'));

  const objects = AddChildNodesCommandBuilder.create();
  definitions.forEach(definition => objects.addNode(definition));

  const command = CompoundCommandBuilder.create()
    .addCommand(layer.createCommand(true))
    .addCommand(objects.createCommand(false))
    .createCommand();

  document.executeCommand(command);
}

main();
