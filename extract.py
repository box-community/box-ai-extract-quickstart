import os

from dotenv import load_dotenv

from box_sdk_gen import (
    AiItemBase,
    BoxClient,
    BoxDeveloperTokenAuth,
    CreateAiExtractStructuredMetadataTemplate,
    CreateAiExtractStructuredMetadataTemplateTypeField,
    CreateFileMetadataByIdScope
)

# Set up environment variables
load_dotenv()

developer_token = os.getenv("BOX_DEVELOPER_TOKEN")
file_id = os.getenv("BOX_FILE_ID")
template_key = os.getenv("BOX_METADATA_TEMPLATE_KEY")

"""
get_box_client initializes and returns a BoxClient using the provided developer token.

Arguments:
- token (str): The Box developer token for authentication.  

Returns:
- BoxClient: An authenticated BoxClient instance.
"""
def get_box_client(token: str) -> BoxClient:
    
    if not developer_token:
        raise ValueError("BOX_DEVELOPER_TOKEN is not set in environment variables.")
    
    auth = BoxDeveloperTokenAuth(token=token)
    client = BoxClient(auth=auth)

    return client

"""
extract_metadata uses Box AI to extract structured metadata from a file based on a specified metadata template.

Arguments:
- client (BoxClient): An authenticated BoxClient instance.
- file_id (str): The ID of the file from which to extract metadata.
- template_key (str): The key of the metadata template to use for extraction.

Returns:
- dict: The extracted metadata as a dictionary.
"""
def extract_metadata(client: BoxClient, file_id: str, template_key: str) -> dict:
    metadata = client.ai.create_ai_extract_structured(
        [AiItemBase(id=file_id)],
        metadata_template=CreateAiExtractStructuredMetadataTemplate(
            template_key=template_key,
            type=CreateAiExtractStructuredMetadataTemplateTypeField.METADATA_TEMPLATE,
            scope="enterprise",
        ),
    )
    
    return metadata.to_dict()['answer']

"""
push_metadata attaches the extracted metadata to the specified file in Box.

Arguments:
- client (BoxClient): An authenticated BoxClient instance.
- file_id (str): The ID of the file to which the metadata will be attached.
- metadata (dict): The metadata to attach to the file.
- template_key (str): The key of the metadata template to use for attachment.

Returns:
- dict: The attached metadata as a dictionary.
"""
def push_metadata(client: BoxClient, file_id: str, metadata: dict, template_key: str) -> dict:
    attached_metadata = client.file_metadata.create_file_metadata_by_id(
        file_id,
        CreateFileMetadataByIdScope.ENTERPRISE,
        template_key,
        metadata,
    )
    return attached_metadata.to_dict()

def main():
    client = get_box_client(token=developer_token)

    # Get the current user and print the ID to validate the client is working
    me = client.users.get_user_me()
    print(f"My user ID is {me.id}")

    metadata = extract_metadata(client=client, file_id=file_id, template_key=template_key)

    # Print the extracted metadata
    print(f"\n\nExtracted Metadata: {metadata}")

    attached_metadata = push_metadata(client=client, file_id=file_id, metadata=metadata, template_key=template_key)

    # Print the metadata attached to the file
    print(f"\n\nAttached Metadata: {attached_metadata}")

if __name__ == "__main__":
    main()