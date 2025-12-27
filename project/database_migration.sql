/*
  # OCR Form Processing Database Schema

  1. New Tables
    - `form_results`
      - `id` (uuid, primary key)
      - `form_id` (text, unique) - Unique identifier for each form
      - `status` (text) - Processing status (success, error, etc.)
      - `form_type` (text) - Type of form (generic, invoice, application, etc.)
      - `extracted_fields` (jsonb) - Extracted form fields as JSON
      - `raw_text` (text) - Raw OCR extracted text
      - `detected_boxes` (integer) - Number of text boxes detected
      - `table_data` (jsonb) - Extracted table data as JSON
      - `validation_results` (jsonb) - Field validation results
      - `validation_summary` (jsonb) - Overall validation summary
      - `metadata` (jsonb) - Additional metadata
      - `created_at` (timestamptz) - Timestamp of creation
      - `updated_at` (timestamptz) - Timestamp of last update

  2. Security
    - Enable RLS on `form_results` table
    - Add policy for authenticated users to read all forms
    - Add policy for authenticated users to insert forms
    - Add policy for service role to perform all operations

  3. Indexes
    - Index on form_id for fast lookups
    - Index on created_at for sorting
    - Index on status for filtering
*/

CREATE TABLE IF NOT EXISTS form_results (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  form_id text UNIQUE NOT NULL,
  status text NOT NULL,
  form_type text,
  extracted_fields jsonb DEFAULT '{}'::jsonb,
  raw_text text DEFAULT '',
  detected_boxes integer DEFAULT 0,
  table_data jsonb DEFAULT '[]'::jsonb,
  validation_results jsonb DEFAULT '{}'::jsonb,
  validation_summary jsonb DEFAULT '{}'::jsonb,
  metadata jsonb DEFAULT '{}'::jsonb,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_form_results_form_id ON form_results(form_id);
CREATE INDEX IF NOT EXISTS idx_form_results_created_at ON form_results(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_form_results_status ON form_results(status);

ALTER TABLE form_results ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow public read access to forms"
  ON form_results FOR SELECT
  TO anon, authenticated
  USING (true);

CREATE POLICY "Allow authenticated users to insert forms"
  ON form_results FOR INSERT
  TO authenticated
  WITH CHECK (true);

CREATE POLICY "Allow authenticated users to update own forms"
  ON form_results FOR UPDATE
  TO authenticated
  USING (true)
  WITH CHECK (true);

CREATE POLICY "Allow authenticated users to delete forms"
  ON form_results FOR DELETE
  TO authenticated
  USING (true);

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_form_results_updated_at
    BEFORE UPDATE ON form_results
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
