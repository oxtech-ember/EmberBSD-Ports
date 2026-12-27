// SPDX-License-Identifier: MIT
// Installed ONNX Runtime C++ API smoke test for EmberBSD.
#include <array>
#include <cmath>
#include <iostream>
#include <onnxruntime_cxx_api.h>

int
main(int argc, char **argv)
{
	if (argc != 3)
		return 2;
	try {
		Ort::Env env(ORT_LOGGING_LEVEL_WARNING, "ort-vm-cxx");
		Ort::SessionOptions options;
		Ort::Session session(env, argv[1], options);
		Ort::MemoryInfo memory = Ort::MemoryInfo::CreateCpu(
		    OrtArenaAllocator, OrtMemTypeDefault);
		std::array<float, 2> values{ 1.25f, -2.5f };
		std::array<int64_t, 1> shape{ 2 }, bad_shape{ 1 };
		const char *input_names[] = { "x" }, *output_names[] = { "y" };
		for (int run = 0; run < 3; run++) {
			auto input = Ort::Value::CreateTensor<float>(memory,
			    values.data(), values.size(), shape.data(), shape.size());
			auto output = session.Run(Ort::RunOptions{ nullptr }, input_names,
			    &input, 1, output_names, 1);
			const float *actual = output[0].GetTensorData<float>();
			if (std::fabs(actual[0] - values[0]) > 1e-6f ||
			    std::fabs(actual[1] - values[1]) > 1e-6f) {
				std::cerr << "run " << run << " returned wrong output\n";
				return 1;
			}
		}
		{
			auto bad = Ort::Value::CreateTensor<float>(memory, values.data(),
			    values.size(), bad_shape.data(), bad_shape.size());
			try {
				(void)session.Run(Ort::RunOptions{ nullptr }, input_names,
				    &bad, 1, output_names, 1);
				std::cerr << "wrong input shape was accepted\n";
				return 1;
			} catch (const Ort::Exception &error) {
				if (error.GetOrtErrorCode() != ORT_INVALID_ARGUMENT)
					throw;
			}
		}
		// A rejected call must not poison the reusable session.
		{
			auto input = Ort::Value::CreateTensor<float>(memory, values.data(),
			    values.size(), shape.data(), shape.size());
			auto output = session.Run(Ort::RunOptions{ nullptr }, input_names,
			    &input, 1, output_names, 1);
			if (std::fabs(output[0].GetTensorData<float>()[1] - values[1]) > 1e-6f)
				return 1;
		}
		try {
			Ort::Session invalid(env, argv[2], options);
			std::cerr << "malformed model was accepted\n";
			return 1;
		} catch (const Ort::Exception &error) {
			if (error.GetOrtErrorCode() != ORT_INVALID_PROTOBUF)
				throw;
		}
		std::cout << "PASS: C++ API inference, invalid shape, malformed model, recovery, repeats\n";
		return 0;
	} catch (const Ort::Exception &error) {
		std::cerr << "ONNX Runtime error " << error.GetOrtErrorCode()
		    << ": " << error.what() << '\n';
		return 1;
	}
}
