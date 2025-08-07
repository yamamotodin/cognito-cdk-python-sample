import aws_cdk as core
import aws_cdk.assertions as assertions

from cognito_cdk_python_sample.cognito_cdk_python_sample_stack import CognitoCdkPythonSampleStack

# example tests. To run these tests, uncomment this file along with the example
# resource in cognito_cdk_python_sample/cognito_cdk_python_sample_stack.py
def test_sqs_queue_created():
    app = core.App()
    stack = CognitoCdkPythonSampleStack(app, "cognito-cdk-python-sample")
    template = assertions.Template.from_stack(stack)

#     template.has_resource_properties("AWS::SQS::Queue", {
#         "VisibilityTimeout": 300
#     })
