/* SPDX-License-Identifier: MIT */
/* Installed ONNX Runtime C API smoke test for EmberBSD. */
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <onnxruntime_c_api.h>

static int
expect_error(const OrtApi *api, OrtStatus *status, OrtErrorCode expected,
    const char *label)
{
	if (status == NULL) {
		fprintf(stderr, "%s: expected error %d, got success\n", label,
		    (int)expected);
		return 1;
	}
	if (api->GetErrorCode(status) != expected) {
		fprintf(stderr, "%s: expected error %d, got %d: %s\n", label,
		    (int)expected, (int)api->GetErrorCode(status),
		    api->GetErrorMessage(status));
		api->ReleaseStatus(status);
		return 1;
	}
	api->ReleaseStatus(status);
	return 0;
}

int
main(int argc, char **argv)
{
	const OrtApi *api = OrtGetApiBase()->GetApi(ORT_API_VERSION);
	OrtEnv *env = NULL;
	OrtSessionOptions *options = NULL;
	OrtSession *session = NULL, *bad_session = NULL;
	OrtMemoryInfo *memory = NULL;
	OrtValue *input = NULL, *output = NULL, *bad_input = NULL;
	OrtStatus *status = NULL;
	const char *input_names[] = { "x" }, *output_names[] = { "y" };
	const OrtValue *inputs[1];
	float values[] = { 1.25f, -2.5f };
	float *actual;
	void *tensor_data = NULL;
	int64_t shape[] = { 2 }, bad_shape[] = { 1 };
	int result = 1;
	int run;

	if (argc != 3)
		return 2;
	status = api->CreateEnv(ORT_LOGGING_LEVEL_WARNING, "ort-vm-c", &env);
	if (status != NULL)
		goto done;
	status = api->CreateSessionOptions(&options);
	if (status != NULL)
		goto done;
	status = api->CreateSession(env, argv[1], options, &session);
	if (status != NULL)
		goto done;
	status = api->CreateCpuMemoryInfo(OrtArenaAllocator, OrtMemTypeDefault,
	    &memory);
	if (status != NULL)
		goto done;
	status = api->CreateTensorWithDataAsOrtValue(memory, values,
	    sizeof(values), shape, 1, ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT, &input);
	if (status != NULL)
		goto done;

	for (run = 0; run < 3; run++) {
		inputs[0] = input;
		status = api->Run(session, NULL, input_names,
		    inputs, 1, output_names, 1, &output);
		if (status != NULL)
			goto done;
		status = api->GetTensorMutableData(output, &tensor_data);
		if (status != NULL)
			goto done;
		actual = tensor_data;
		if (fabsf(actual[0] - values[0]) > 1e-6f ||
		    fabsf(actual[1] - values[1]) > 1e-6f) {
			fprintf(stderr, "run %d returned [%g, %g], expected [%g, %g]\n",
			    run, actual[0], actual[1], values[0], values[1]);
			goto done;
		}
		api->ReleaseValue(output);
		output = NULL;
	}

	status = api->CreateTensorWithDataAsOrtValue(memory, values,
	    sizeof(values), bad_shape, 1, ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT,
	    &bad_input);
	if (status != NULL)
		goto done;
	inputs[0] = bad_input;
	status = api->Run(session, NULL, input_names, inputs, 1, output_names, 1,
	    &output);
	if (expect_error(api, status, ORT_INVALID_ARGUMENT, "wrong input shape") != 0) {
		status = NULL;
		goto done;
	}
	status = NULL;
	api->ReleaseValue(bad_input);
	bad_input = NULL;
	inputs[0] = input;
	status = api->Run(session, NULL, input_names, inputs, 1, output_names, 1,
	    &output);
	if (status != NULL)
		goto done;
	api->ReleaseValue(output);
	output = NULL;

	status = api->CreateSession(env, argv[2], options, &bad_session);
	if (expect_error(api, status, ORT_INVALID_PROTOBUF, "malformed model") != 0) {
		status = NULL;
		goto done;
	}
	status = NULL;
	result = 0;
	puts("PASS: C API inference, invalid shape, malformed model, recovery, repeats");
done:
	if (status != NULL) {
		fprintf(stderr, "ONNX Runtime error: %s\n", api->GetErrorMessage(status));
		api->ReleaseStatus(status);
	}
	if (output != NULL) api->ReleaseValue(output);
	if (bad_input != NULL) api->ReleaseValue(bad_input);
	if (input != NULL) api->ReleaseValue(input);
	if (memory != NULL) api->ReleaseMemoryInfo(memory);
	if (session != NULL) api->ReleaseSession(session);
	if (bad_session != NULL) api->ReleaseSession(bad_session);
	if (options != NULL) api->ReleaseSessionOptions(options);
	if (env != NULL) api->ReleaseEnv(env);
	return result;
}
