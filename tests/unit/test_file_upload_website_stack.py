import aws_cdk as core
import aws_cdk.assertions as assertions

from file_upload_website.file_upload_website_stack import FileUploadWebsiteStack

# example tests. To run these tests, uncomment this file along with the example
# resource in file_upload_website/file_upload_website_stack.py
def test_sqs_queue_created():
    app = core.App()
    stack = FileUploadWebsiteStack(app, "file-upload-website")
    template = assertions.Template.from_stack(stack)

#     template.has_resource_properties("AWS::SQS::Queue", {
#         "VisibilityTimeout": 300
#     })
