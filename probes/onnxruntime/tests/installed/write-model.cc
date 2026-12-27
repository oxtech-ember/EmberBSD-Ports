// SPDX-License-Identifier: MIT
#include <fstream>
#include <iostream>
#include <cstdlib>
#include <string>

#include <onnx/checker.h>
#include <onnx/onnx-ml.pb.h>

namespace {

void require(bool condition, const char* message) {
  if (!condition) {
    std::cerr << "FAIL: " << message << '\n';
    std::exit(1);
  }
}

void set_float_vector(onnx::ValueInfoProto* value, const char* name) {
  value->set_name(name);
  auto* tensor = value->mutable_type()->mutable_tensor_type();
  tensor->set_elem_type(onnx::TensorProto_DataType_FLOAT);
  tensor->mutable_shape()->add_dim()->set_dim_value(2);
}

onnx::ModelProto make_identity_model() {
  onnx::ModelProto model;
  model.set_ir_version(8);
  model.set_producer_name("emberbsd-onnx-consumer-check");
  model.set_producer_version("1");

  auto* opset = model.add_opset_import();
  opset->set_domain("");
  opset->set_version(13);

  auto* graph = model.mutable_graph();
  graph->set_name("identity");
  auto* node = graph->add_node();
  node->set_op_type("Identity");
  node->add_input("x");
  node->add_output("y");
  set_float_vector(graph->add_input(), "x");
  set_float_vector(graph->add_output(), "y");
  return model;
}

}  // namespace

int main(int argc, char** argv) {
  if (argc != 3) return 2;
  const onnx::ModelProto model = make_identity_model();
  onnx::checker::check_model(model);

  std::string encoded;
  require(model.SerializeToString(&encoded), "Identity model serialization");

  onnx::ModelProto decoded;
  require(decoded.ParseFromString(encoded), "Identity model parsing");
  require(decoded.graph().node_size() == 1, "decoded graph node count");
  require(decoded.graph().node(0).op_type() == "Identity", "decoded Identity node");
  onnx::checker::check_model(decoded);

  const std::string malformed("\x0a\x05\x01", 3);
  onnx::ModelProto invalid;
  require(!invalid.ParseFromString(malformed), "reject malformed protobuf wire data");

  std::ofstream good(argv[1], std::ios::binary);
  std::ofstream bad(argv[2], std::ios::binary);
  good << encoded;
  bad << malformed;
  good.close();
  bad.close();
  require(good && bad, "write model fixtures");
  std::cout << "PASS: ONNX Identity graph validates, serializes, and parses; malformed data is rejected\n";
  return 0;
}
