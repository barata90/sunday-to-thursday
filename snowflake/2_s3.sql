-- Let Snowflake read the landing folder in S3. Needed only when the pipeline runs on AWS.

USE ROLE ACCOUNTADMIN;

CREATE STORAGE INTEGRATION IF NOT EXISTS WEEK_S3
    TYPE = EXTERNAL_STAGE
    STORAGE_PROVIDER = 'S3'
    ENABLED = TRUE
    STORAGE_AWS_ROLE_ARN = '<SnowflakeRole from the output of cdk deploy>'
    STORAGE_ALLOWED_LOCATIONS = ('s3://<Bucket from the output of cdk deploy>/landing/');

-- Put STORAGE_AWS_IAM_USER_ARN and STORAGE_AWS_EXTERNAL_ID from this answer into
--   cdk deploy -c snowflake_iam_user=... -c snowflake_external_id=...
DESC INTEGRATION WEEK_S3;

GRANT USAGE ON INTEGRATION WEEK_S3 TO ROLE WEEK_BUILDER;

USE ROLE WEEK_BUILDER;
CREATE STAGE IF NOT EXISTS WEEK.RAW.LANDING_S3
    URL = 's3://<Bucket from the output of cdk deploy>/landing/'
    STORAGE_INTEGRATION = WEEK_S3;

LIST @WEEK.RAW.LANDING_S3;
