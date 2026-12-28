resource "aws_dynamodb_table" "accomplishments" {
  name         = "s33ding-accomplishments"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }

  tags = {
    Project = "my_resume"
  }
}

output "accomplishments_table_name" {
  value = aws_dynamodb_table.accomplishments.name
}
